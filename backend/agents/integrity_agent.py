"""
SEFS Integrity Agent
Prevents infinite loops caused by file movement triggering new events.
Filters out system-generated and self-triggered events.
"""

import os
import time
from typing import Set
from pathlib import Path
from config import Config


class IntegrityAgent:
    """
    Guards against infinite event loops.
    
    When SEFS moves files into cluster folders, the watchdog detects 
    these moves as new events. The IntegrityAgent filters these out 
    to prevent infinite re-processing.
    """

    def __init__(self):
        self._ignored_paths: Set[str] = set()
        self._recently_moved: dict = {}  # path → timestamp
        self._cooldown_seconds: float = 3.0
        print("[INTEGRITY_AGENT] Initialized")

    def should_ignore(self, file_path: str, folder_agent=None) -> bool:
        """
        Determine if a file event should be ignored.
        
        Returns True if:
            - File is not a supported type
            - Path is in the ignore list
            - File was recently moved by SEFS
            - File is a hidden/system file
            - Path is a directory
            - FolderAgent reports a move is in progress for this path
        """
        # Ignore directories
        if os.path.isdir(file_path):
            return True

        # Ignore hidden and system files
        basename = os.path.basename(file_path)
        if basename.startswith(".") or basename.startswith("~"):
            return True

        # Ignore temp files
        if basename.endswith(".tmp") or basename.endswith(".partial"):
            return True

        # Check extensions
        ext = Path(file_path).suffix.lower()
        if ext not in Config.SUPPORTED_EXTENSIONS:
            return True

        # Check explicit ignore list
        normalized = os.path.normpath(file_path)
        if normalized in self._ignored_paths:
            return True

        # Check if recently moved
        if normalized in self._recently_moved:
            elapsed = time.time() - self._recently_moved[normalized]
            if elapsed < self._cooldown_seconds:
                print(f"[INTEGRITY] Ignoring recently moved file: {basename}")
                return True
            else:
                # Cooldown expired, remove from tracking
                del self._recently_moved[normalized]

        # Check FolderAgent's move-in-progress list
        if folder_agent and folder_agent.is_move_in_progress(file_path):
            print(f"[INTEGRITY] Ignoring file with move in progress: {basename}")
            return True

        return False

    def mark_as_moved(self, old_path: str, new_path: str):
        """Mark paths as recently moved to suppress events."""
        self._recently_moved[os.path.normpath(old_path)] = time.time()
        self._recently_moved[os.path.normpath(new_path)] = time.time()

    def add_ignore(self, path: str):
        """Add a path to the permanent ignore list."""
        self._ignored_paths.add(os.path.normpath(path))

    def remove_ignore(self, path: str):
        """Remove a path from the ignore list."""
        self._ignored_paths.discard(os.path.normpath(path))

    def cleanup_expired(self):
        """Remove expired entries from the recently_moved tracker."""
        now = time.time()
        expired = [
            path for path, ts in self._recently_moved.items()
            if now - ts > self._cooldown_seconds
        ]
        for path in expired:
            del self._recently_moved[path]

    def is_file_stable(self, file_path: str, wait_seconds: float = 0.5) -> bool:
        """
        Check if a file has finished being written.
        Compares file size at two time points.
        """
        try:
            size1 = os.path.getsize(file_path)
            time.sleep(wait_seconds)
            size2 = os.path.getsize(file_path)
            return size1 == size2
        except OSError:
            return False
