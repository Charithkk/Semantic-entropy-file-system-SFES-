"""
SEFS File System Watcher
Uses watchdog to monitor SEFS_ROOT for file changes.
Debounces events and triggers the processing pipeline.
"""

import os
import time
import asyncio
import threading
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from config import Config


class SEFSEventHandler(FileSystemEventHandler):
    """
    Custom watchdog event handler for SEFS.
    
    Detects file creation, modification, deletion, and movement.
    Debounces rapid events to avoid processing incomplete files.
    """

    def __init__(self, callback, integrity_agent, folder_agent):
        super().__init__()
        self.callback = callback  # async function to call
        self.integrity_agent = integrity_agent
        self.folder_agent = folder_agent
        self._debounce_timers = {}
        self._lock = threading.Lock()
        self._loop = None

    def set_event_loop(self, loop):
        """Set the asyncio event loop for scheduling callbacks."""
        self._loop = loop

    def on_created(self, event: FileSystemEvent):
        """Handle file creation events."""
        if event.is_directory:
            return
        self._schedule_processing(event.src_path, "created")

    def on_modified(self, event: FileSystemEvent):
        """Handle file modification events."""
        if event.is_directory:
            return
        self._schedule_processing(event.src_path, "modified")

    def on_deleted(self, event: FileSystemEvent):
        """Handle file deletion events."""
        if event.is_directory:
            return
        self._schedule_processing(event.src_path, "deleted")

    def on_moved(self, event: FileSystemEvent):
        """Handle file move/rename events."""
        if event.is_directory:
            return
        self._schedule_processing(
            event.src_path, "moved",
            extra={"dest_path": event.dest_path}
        )

    def _schedule_processing(self, file_path: str, event_type: str, extra: dict = None):
        """Debounce file events to avoid processing incomplete operations."""
        # Check integrity agent
        if self.integrity_agent.should_ignore(file_path, self.folder_agent):
            return

        with self._lock:
            # Cancel existing timer for this path
            key = file_path
            if key in self._debounce_timers:
                self._debounce_timers[key].cancel()

            # Schedule new processing after debounce delay
            timer = threading.Timer(
                Config.DEBOUNCE_DELAY,
                self._trigger_callback,
                args=[file_path, event_type, extra]
            )
            self._debounce_timers[key] = timer
            timer.start()

    def _trigger_callback(self, file_path: str, event_type: str, extra: dict = None):
        """Trigger the async callback from the timer thread."""
        with self._lock:
            self._debounce_timers.pop(file_path, None)

        if self._loop and self._loop.is_running():
            asyncio.run_coroutine_threadsafe(
                self.callback(file_path, event_type, extra or {}),
                self._loop
            )
        else:
            print(f"[WATCHER] Event loop not available for: {file_path}")


class FileWatcher:
    """
    Watches SEFS_ROOT for file system changes using watchdog.
    """

    def __init__(self, callback, integrity_agent, folder_agent):
        self.root = Config.SEFS_ROOT
        self.handler = SEFSEventHandler(callback, integrity_agent, folder_agent)
        self.observer = Observer()
        print(f"[WATCHER] Watching: {self.root}")

    def start(self, event_loop):
        """Start file system watching."""
        self.handler.set_event_loop(event_loop)
        self.observer.schedule(self.handler, self.root, recursive=True)
        self.observer.start()
        print("[WATCHER] Started monitoring file system")

    def stop(self):
        """Stop file system watching."""
        self.observer.stop()
        self.observer.join()
        print("[WATCHER] Stopped")
