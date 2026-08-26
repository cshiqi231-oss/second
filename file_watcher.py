"""
File Watcher — 基于 watchdog 的目录监控模块
============================================
监控指定目录的文件增/删/改事件，通过回调通知上层。
"""

import threading
import time
from pathlib import Path
from typing import Callable

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class SyncEventHandler(FileSystemEventHandler):
    """Handle file system events and dispatch to callback."""

    def __init__(self, callback: Callable[[str, str, bool], None], ignore_patterns: list[str]):
        super().__init__()
        self.callback = callback
        self.ignore_patterns = set(ignore_patterns)
        self._pending: dict[str, float] = {}
        self._debounce = 0.3  # seconds

    def _should_ignore(self, path: str) -> bool:
        return any(p in path for p in self.ignore_patterns)

    def _debounced(self, event_type: str, path: str, is_directory: bool = False):
        """Debounce duplicate events for the same file/directory."""
        now = time.time()
        key = f"{event_type}:{path}"
        last = self._pending.get(key, 0)
        if now - last < self._debounce:
            return
        self._pending[key] = now
        if not self._should_ignore(path):
            self.callback(event_type, path, is_directory)

    def on_created(self, event):
        self._debounced("created", event.src_path, event.is_directory)

    def on_modified(self, event):
        # Still ignore directory modification events — they fire when files
        # inside the directory change, which we already catch via file events.
        if not event.is_directory:
            self._debounced("modified", event.src_path, False)

    def on_deleted(self, event):
        self._debounced("deleted", event.src_path, event.is_directory)

    def on_moved(self, event):
        # Treat move as delete + create (files and directories)
        self._debounced("deleted", event.src_path, event.is_directory)
        self._debounced("created", event.dest_path, event.is_directory)


class FileWatcher:
    """Wrapper around watchdog Observer for easy start/stop."""

    def __init__(
        self,
        watch_dir: Path,
        on_change: Callable[[str, str, bool], None],
        ignore_patterns: list[str] | None = None,
    ):
        self.watch_dir = watch_dir.resolve()
        self.on_change = on_change
        self.ignore_patterns = ignore_patterns or []

        self._observer: Observer | None = None
        self._running = False

    def _make_handler(self):
        return SyncEventHandler(
            callback=self._safe_callback,
            ignore_patterns=self.ignore_patterns,
        )

    def _safe_callback(self, event_type: str, path: str, is_directory: bool):
        """Wrapper to catch exceptions in user callback."""
        try:
            self.on_change(event_type, path, is_directory)
        except Exception:
            pass

    def start(self):
        """Start watching the directory. Creates a fresh observer each time."""
        if self._running:
            return
        if not self.watch_dir.exists():
            self.watch_dir.mkdir(parents=True, exist_ok=True)

        self._observer = Observer()
        self._observer.schedule(self._make_handler(), str(self.watch_dir), recursive=True)
        self._observer.start()
        self._running = True

    def stop(self):
        """Stop watching."""
        if not self._running:
            return
        if self._observer:
            self._observer.stop()
            self._observer.join(timeout=2.0)
            self._observer = None
        self._running = False

    def is_running(self) -> bool:
        return self._running
