# -*- coding: utf-8 -*-
import fitz
import os, sys, json, base64, time, io
import urllib.request, urllib.parse

PDF_PATH = r"E:\aiworkspace\数据结构\_教学大纲-2026spring.pdf"
IMG_DIR = r"E:\aiworkspace\数据结构\_syllabus_images"
OUTPUT_FILE = r"E:\aiworkspace\数据结构\_syllabus_ocr_results.txt"

os.makedirs(IMG_DIR, exist_ok=True)

doc = fitz.open(PDF_PATH)

# Pages to OCR: cover page, "why study" pages, exam emphasis page
# Focus on pages with many images but little text
PAGES_TO_OCR = [1, 5, 6, 7, 14, 16]  # 1-indexed

print("Rendering pages for OCR...")
rendered = {}

for pg in PAGES_TO_OCR:
    page = doc[pg - 1]
    # 250 DPI - good balance
    mat = fitz.Matrix(250/72, 250/72)
    pix = page.get_pixmap(matrix=mat)
    
    # Save as JPEG with compression for smaller file size
    jpg_path = os.path.join(IMG_DIR, f"page_{pg:02d}_ocr.jpg")
    pix.save(jpg_path)
    
    file_size = os.path.getsize(jpg_path)
    print(f"  Page {pg}: {pix.width}x{pix.height}, {file_size} bytes -> {jpg_path}")
    rendered[pg] = jpg_path

def ocr_space_jpg(jpg_path, language="chs"):
    """OCR using OCR.space API with JPEG compression if needed"""
    with open(jpg_path, "rb") as f:
        file_bytes = f.read()
    
    original_size = len(file_bytes)
    
    # If still too large, reduce quality further
    if len(file_bytes) > 900000:
        print(f"    Compressing further (was {len(file_bytes)} bytes)...")
        # Open with PIL if available, otherwise use fitz re-compress
        try:
            from PIL import Image
            img = Image.open(jpg_path)
            compressed_path = jpg_path.replace(".jpg", "_compressed.jpg")
            img.save(compressed_path, "JPEG", quality=50)
            with open(compressed_path, "rb") as f:
                file_bytes = f.read()
            print(f"    Compressed to {len(file_bytes)} bytes")
        except ImportError:
            # Use fitz to re-render at lower resolution
            print(f"    Re-rendering at lower res...")
            page_num = int(os.path.basename(jpg_path).split("_")[1])
            page = doc[page_num - 1]
            mat = fitz.Matrix(150/72, 150/72)
            pix = page.get_pixmap(matrix=mat)
            compressed_path = jpg_path.replace(".jpg", "_compressed.jpg")
            pix.save(compressed_path)
            with open(compressed_path, "rb") as f:
                file_bytes = f.read()
            print(f"    Re-rendered to {len(file_bytes)} bytes")
        
        if len(file_bytes) > 900000:
            return f"[Image still too large: {len(file_bytes)} bytes]"
    
    b64 = base64.b64encode(file_bytes).decode("utf-8")
    
    payload = {
        "apikey": "helloworld",
        "language": language,
        "isOverlayRequired": "false",
        "base64Image": "data:image/jpeg;base64," + b64,
        "OCREngine": "2",
        "isTable": "true",  # Enable table detection
    }
    
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request("https://api.ocr.space/parse/image", data=data)
    
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            
            if result.get("IsErroredOnProcessing"):
                err = result.get("ErrorMessage", "unknown")
                return f"[OCR Error: {err}]"
            
            parsed = result.get("ParsedResults", [])
            if not parsed:
                return "[OCR returned no results]"
            
            text = parsed[0].get("ParsedText", "")
            exit_code = parsed[0].get("FileParseExitCode", -1)
            
            if exit_code != 1:
                details = parsed[0].get("ErrorMessage", "")
                return f"[OCR exit code {exit_code}: {details}]"
            
            return text
    except Exception as e:
        return f"[OCR Exception: {e}]"

# Run OCR
print("\n--- Running OCR.space API ---")
ocr_results = {}

for pg in PAGES_TO_OCR:
    jpg_path = rendered[pg]
    print(f"\nOCR-ing page {pg}...")
    
    # Try Chinese first, then English
    result = ocr_space_jpg(jpg_path, language="chs")
    ocr_results[pg] = result
    
    preview = result[:500] if result else "None"
    print(f"  Result ({len(result) if result else 0} chars): {preview}")
    
    time.sleep(1.5)  # Rate limit

# Write results
print(f"\n--- Writing results to {OUTPUT_FILE} ---")
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("="*80 + "\n")
    f.write("OCR Results - Image-heavy pages\n")
    f.write("="*80 + "\n\n")
    
    for pg in PAGES_TO_OCR:
        result = ocr_results.get(pg, "[Not processed]")
        f.write(f"\n{'='*80}\n")
        f.write(f"=== PAGE {pg} ===\n")
        f.write(f"Image: {rendered[pg]}\n")
        f.write(f"Size: {os.path.getsize(rendered[pg])} bytes\n")
        f.write(f"OCR Result ({len(result) if result else 0} chars):\n")
        f.write(f"{'='*80}\n")
        f.write(result)
        f.write("\n\n")
    
    f.write("\n" + "="*80 + "\n")
    f.write("End of OCR results\n")

print("Done!")
