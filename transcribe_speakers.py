"""
Speaker Diarization + Speech-to-Text Transcription Tool
========================================================
Extracts speaker identities and transcribed text from MP3/WAV audio files.

Pipeline:
  1. pyannote.audio → speaker diarization (who speaks when)
  2. faster-whisper → ASR transcription (what they say)
  3. Merge → timed segments with speaker labels + text

Dependencies:
  - faster-whisper  (ASR, CPU-optimized via CTranslate2)
  - pyannote.audio  (speaker diarization)
  - torch, torchaudio, soundfile

Prerequisites:
  - Set HF_TOKEN environment variable for pyannote model access
    (get token from https://huggingface.co/settings/tokens)
  - Accept pyannote model terms at:
    https://huggingface.co/pyannote/speaker-diarization-3.1
    https://huggingface.co/pyannote/segmentation-3.0

Usage:
  python transcribe_speakers.py input.mp3
  python transcribe_speakers.py input.mp3 --model medium --language zh
  python transcribe_speakers.py input.mp3 --diarize-only
  python transcribe_speakers.py input.mp3 --transcribe-only --model large-v3

Output formats:
  - Console: speaker-separated transcript with timestamps
  - JSON file: structured output with segments
  - SRT file: subtitle file with speaker labels
"""

import argparse
import json
import os
import sys
import time
import warnings
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional

import numpy as np
import soundfile as sf
import torch
import torchaudio

# Suppress non-critical warnings
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", message=".*huggingface_hub.*")
warnings.filterwarnings("ignore", message=".*symlink.*")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")


@dataclass
class SpeakerSegment:
    """A single speech segment with speaker label."""
    speaker: str
    start: float  # seconds
    end: float    # seconds
    text: str


@dataclass
class DiarizationSegment:
    """Raw diarization segment."""
    start: float
    end: float
    speaker: str


# ============================================================
#  Speaker Diarization (pyannote.audio)
# ============================================================

def load_audio(filepath: str, target_sr: int = 16000) -> tuple[np.ndarray, int]:
    """Load audio file (MP3/WAV/etc) and resample to target sample rate.

    Uses soundfile for loading (no FFmpeg required) with torchaudio fallback.
    Returns (waveform_1d, sample_rate).
    """
    print(f"[load] Reading: {filepath}")

    # Try soundfile first (no FFmpeg dependency)
    try:
        waveform, sr = sf.read(filepath, dtype='float32')
        # Convert to mono if stereo
        if waveform.ndim > 1 and waveform.shape[1] > 1:
            waveform = waveform.mean(axis=1)
        waveform_1d = waveform.astype(np.float32)
    except Exception:
        # Fallback to torchaudio
        waveform, sr = torchaudio.load(filepath)
        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)
        waveform_1d = waveform.squeeze(0).numpy().astype(np.float32)

    # Resample if needed
    if sr != target_sr:
        import scipy.signal
        # Use scipy for high-quality resampling
        duration = len(waveform_1d) / sr
        target_len = int(duration * target_sr)
        waveform_1d = scipy.signal.resample(waveform_1d, target_len).astype(np.float32)

    print(f"[load] {len(waveform_1d)/target_sr:.1f}s, {target_sr}Hz, mono")
    return waveform_1d, target_sr


def run_diarization(audio: np.ndarray, sample_rate: int,
                    hf_token: Optional[str] = None) -> List[DiarizationSegment]:
    """Run speaker diarization using pyannote.audio.

    Args:
        audio: 1D numpy array of audio samples
        sample_rate: Audio sample rate (must be 16000)
        hf_token: HuggingFace token (or set HF_TOKEN env var)

    Returns:
        List of DiarizationSegment with start, end, speaker label
    """
    from pyannote.audio import Pipeline

    token = hf_token or os.environ.get("HF_TOKEN")
    if not token:
        raise ValueError(
            "HF_TOKEN environment variable not set.\n"
            "  1. Get token: https://huggingface.co/settings/tokens\n"
            "  2. Accept model terms:\n"
            "     https://huggingface.co/pyannote/speaker-diarization-3.1\n"
            "     https://huggingface.co/pyannote/segmentation-3.0\n"
            "  3. Set: $env:HF_TOKEN='your_token_here'\n"
            "  4. Or pass: --hf-token YOUR_TOKEN"
        )

    print("[diarize] Loading pyannote model (first run downloads ~500MB)...")
    t0 = time.time()

    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-3.1",
        token=token,
    )

    # Move to CPU explicitly
    pipeline.to(torch.device("cpu"))

    print(f"[diarize] Model loaded in {time.time()-t0:.1f}s")
    print(f"[diarize] Running diarization on {len(audio)/sample_rate:.1f}s audio (CPU - may take several minutes)...")

    t1 = time.time()

    # Prepare audio as PyTorch tensor (pyannote expects [channels, samples])
    audio_tensor = torch.from_numpy(audio).unsqueeze(0)

    # Run diarization
    diarization = pipeline({"waveform": audio_tensor, "sample_rate": sample_rate})

    elapsed = time.time() - t1
    print(f"[diarize] Done in {elapsed:.1f}s ({elapsed/(len(audio)/sample_rate):.1f}x realtime)")

    # Extract segments (pyannote v4.x: access via .speaker_diarization)
    segments = []
    for turn, _, speaker in diarization.speaker_diarization.itertracks(yield_label=True):
        segments.append(DiarizationSegment(
            start=turn.start,
            end=turn.end,
            speaker=speaker,
        ))

    print(f"[diarize] Found {len(segments)} speaker segments, {len(set(s.speaker for s in segments))} unique speakers")
    return segments


# ============================================================
#  Speech-to-Text (faster-whisper)
# ============================================================

def run_transcription(audio: np.ndarray, sample_rate: int,
                      model_size: str = "medium",
                      language: Optional[str] = None,
                      beam_size: int = 5,
                      vad_filter: bool = True) -> List[dict]:
    """Run ASR transcription using faster-whisper.

    Args:
        audio: 1D numpy array of audio samples
        sample_rate: Audio sample rate (must be 16000)
        model_size: Model size (tiny, base, small, medium, large-v2, large-v3)
        language: Language code (e.g., 'zh', 'en', None for auto-detect)
        beam_size: Beam search size (higher = more accurate but slower)
        vad_filter: Enable Voice Activity Detection filtering

    Returns:
        List of dicts with 'start', 'end', 'text' keys
    """
    from faster_whisper import WhisperModel

    print(f"[transcribe] Loading faster-whisper model '{model_size}' (CPU, int8)...")
    t0 = time.time()

    # int8 quantization gives ~2x speedup on CPU with minimal accuracy loss
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    print(f"[transcribe] Model loaded in {time.time()-t0:.1f}s")
    print(f"[transcribe] Transcribing {len(audio)/sample_rate:.1f}s audio...")

    t1 = time.time()

    segments, info = model.transcribe(
        audio,
        language=language,
        beam_size=beam_size,
        vad_filter=vad_filter,
        vad_parameters=dict(
            min_silence_duration_ms=500,
        ),
    )

    results = []
    for seg in segments:
        results.append({
            "start": seg.start,
            "end": seg.end,
            "text": seg.text.strip(),
        })

    elapsed = time.time() - t1
    detected_lang = info.language
    lang_prob = info.language_probability
    print(f"[transcribe] Done in {elapsed:.1f}s, detected language: {detected_lang} (prob={lang_prob:.2f})")
    print(f"[transcribe] {len(results)} segments transcribed")

    return results


# ============================================================
#  Merge Pipeline
# ============================================================

def merge_diarization_and_transcription(
    diar_segments: List[DiarizationSegment],
    trans_segments: List[dict],
    padding: float = 0.1
) -> List[SpeakerSegment]:
    """Merge diarization speaker labels with transcription text.

    Strategy: For each diarization segment, collect all transcription segments
    that overlap with it. If no transcription falls within a diarization segment,
    that segment is skipped (likely non-verbal).

    Args:
        diar_segments: Speaker-labeled time segments from pyannote
        trans_segments: Transcribed text segments from faster-whisper
        padding: Extra seconds padding around each diarization segment for matching

    Returns:
        Merged list of SpeakerSegment
    """
    merged = []
    used_trans = set()  # Track which transcription segments have been assigned

    for diar in diar_segments:
        # Collect transcription segments that overlap this diarization segment
        texts = []
        for i, trans in enumerate(trans_segments):
            if i in used_trans:
                continue
            # Check overlap
            overlap_start = max(diar.start - padding, trans["start"])
            overlap_end = min(diar.end + padding, trans["end"])
            if overlap_start < overlap_end:
                if trans["text"]:
                    texts.append(trans)
                    used_trans.add(i)

        if texts:
            # Sort by start time and concatenate
            texts.sort(key=lambda t: t["start"])
            combined_text = " ".join(t["text"] for t in texts)
            seg_start = texts[0]["start"]
            seg_end = texts[-1]["end"]

            merged.append(SpeakerSegment(
                speaker=diar.speaker,
                start=seg_start,
                end=seg_end,
                text=combined_text,
            ))

    # Sort by start time
    merged.sort(key=lambda s: s.start)
    return merged


# ============================================================
#  Output Formatters
# ============================================================

def format_timestamp(seconds: float) -> str:
    """Convert seconds to HH:MM:SS.mmm format."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}"


def format_srt_timestamp(seconds: float) -> str:
    """Convert seconds to SRT format: HH:MM:SS,mmm."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def output_console(segments: List[SpeakerSegment], title: str = ""):
    """Print formatted transcript to console."""
    print("\n" + "=" * 70)
    print(f"  TRANSCRIPT: {title}")
    print("=" * 70)

    current_speaker = None
    for seg in segments:
        if seg.speaker != current_speaker:
            current_speaker = seg.speaker
            print(f"\n  [{current_speaker}]")
        ts = format_timestamp(seg.start)
        print(f"  {ts}  {seg.text}")

    print("\n" + "=" * 70)


def output_json(segments: List[SpeakerSegment], filepath: str):
    """Write structured JSON output."""
    data = {
        "segments": [asdict(seg) for seg in segments],
        "speakers": list(set(s.speaker for s in segments)),
        "total_segments": len(segments),
        "duration": segments[-1].end if segments else 0,
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[output] JSON saved to: {filepath}")


def output_srt(segments: List[SpeakerSegment], filepath: str):
    """Write SRT subtitle file with speaker labels."""
    with open(filepath, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, 1):
            f.write(f"{i}\n")
            f.write(f"{format_srt_timestamp(seg.start)} --> {format_srt_timestamp(seg.end)}\n")
            f.write(f"[{seg.speaker}] {seg.text}\n\n")
    print(f"[output] SRT saved to: {filepath}")


# ============================================================
#  Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Speaker Diarization + ASR Transcription from audio files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python transcribe_speakers.py meeting.mp3
  python transcribe_speakers.py recording.mp3 --model large-v3 --language zh
  python transcribe_speakers.py audio.wav --diarize-only
  python transcribe_speakers.py audio.wav --transcribe-only --model medium

Prerequisites:
  Set HF_TOKEN environment variable before first use:
    $env:HF_TOKEN='hf_your_token_here'

  Or pass directly:
    python transcribe_speakers.py audio.mp3 --hf-token hf_xxx
        """,
    )

    parser.add_argument("input", help="Input audio file (MP3, WAV, FLAC, M4A, etc.)")
    parser.add_argument("--model", default="medium",
                        choices=["tiny", "base", "small", "medium", "large-v2", "large-v3"],
                        help="Whisper model size (default: medium). "
                             "Tiny=~75MB fastest, Large-v3=~3GB most accurate.")
    parser.add_argument("--language", default=None,
                        help="Language code (e.g., 'zh', 'en'). Auto-detect if not set.")
    parser.add_argument("--beam-size", type=int, default=5,
                        help="Beam search size for ASR (default: 5)")
    parser.add_argument("--hf-token", default=None,
                        help="HuggingFace token for pyannote models")
    parser.add_argument("--diarize-only", action="store_true",
                        help="Only run speaker diarization (no transcription)")
    parser.add_argument("--transcribe-only", action="store_true",
                        help="Only run transcription (no speaker labels)")
    parser.add_argument("--no-vad", action="store_true",
                        help="Disable VAD filtering in transcription")
    parser.add_argument("--output-dir", default=None,
                        help="Output directory for JSON/SRT files (default: same as input)")
    parser.add_argument("--json", action="store_true", default=True,
                        help="Output JSON file")
    parser.add_argument("--srt", action="store_true",
                        help="Output SRT subtitle file")
    parser.add_argument("--no-json", action="store_true",
                        help="Skip JSON output")

    args = parser.parse_args()

    # Validate input file
    if not os.path.exists(args.input):
        print(f"Error: File not found: {args.input}")
        sys.exit(1)

    # Load audio
    audio, sr = load_audio(args.input)

    title = Path(args.input).stem
    diar_segments = []
    trans_segments = []

    # Step 1: Speaker Diarization
    if not args.transcribe_only:
        try:
            diar_segments = run_diarization(audio, sr, hf_token=args.hf_token)
        except ValueError as e:
            print(f"\n[ERROR] {e}")
            sys.exit(1)
        if args.diarize_only:
            print("\n[Diarization Results]")
            for seg in diar_segments:
                print(f"  [{format_timestamp(seg.start)} -> {format_timestamp(seg.end)}] {seg.speaker}")
            return

    # Step 2: ASR Transcription
    if not args.diarize_only:
        trans_segments = run_transcription(
            audio, sr,
            model_size=args.model,
            language=args.language,
            beam_size=args.beam_size,
            vad_filter=not args.no_vad,
        )
        if args.transcribe_only:
            print("\n[Transcription Results]")
            for seg in trans_segments:
                print(f"  [{format_timestamp(seg['start'])} -> {format_timestamp(seg['end'])}] {seg['text']}")
            return

    # Step 3: Merge
    if diar_segments and trans_segments:
        merged = merge_diarization_and_transcription(diar_segments, trans_segments)
    elif diar_segments:
        merged = [SpeakerSegment(s.speaker, s.start, s.end, "") for s in diar_segments]
    else:
        merged = [SpeakerSegment("UNKNOWN", s["start"], s["end"], s["text"]) for s in trans_segments]

    # Output
    output_console(merged, title)

    output_dir = args.output_dir or str(Path(args.input).parent)
    base = Path(args.input).stem

    if not args.no_json:
        output_json(merged, os.path.join(output_dir, f"{base}_transcript.json"))

    if args.srt:
        output_srt(merged, os.path.join(output_dir, f"{base}_transcript.srt"))


if __name__ == "__main__":
    main()
