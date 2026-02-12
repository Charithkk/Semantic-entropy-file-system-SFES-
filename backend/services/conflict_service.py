"""
SEFS Conflict Resolution Service
Manages conflicts between manual and automatic organization.
"""

import os
import json
from pathlib import Path
from typing import Dict, Set, List, Optional
from datetime import datetime


class ConflictService:
    """Handles file pinning, manual overrides, and semantic bookmarks."""
    
    def __init__(self, config_dir: str = "backend/data"):
        self.config_dir = config_dir
        os.makedirs(config_dir, exist_ok=True)
        
        self.pins_file = os.path.join(config_dir, "pinned_files.json")
        self.overrides_file = os.path.join(config_dir, "manual_overrides.json")
        self.bookmarks_file = os.path.join(config_dir, "semantic_bookmarks.json")
        
        # {file_path: {"folder": folder_path, "timestamp": ISO8601, "reason": "user pinned"}}
        self.pinned_files: Dict[str, dict] = self._load_json(self.pins_file)
        
        # {file_path: {"from_folder": old, "to_folder": new, "timestamp": ISO8601}}
        self.manual_overrides: Dict[str, dict] = self._load_json(self.overrides_file)
        
        # {bookmark_name: {"files": [paths], "description": str, "color": str}}
        self.semantic_bookmarks: Dict[str, dict] = self._load_json(self.bookmarks_file)
        
        print("[CONFLICT_SERVICE] Initialized")
    
    def _load_json(self, filepath: str) -> dict:
        """Load JSON data from file, return empty dict if not found."""
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"[CONFLICT_SERVICE] Error loading {filepath}: {e}")
        return {}
    
    def _save_json(self, filepath: str, data: dict):
        """Save JSON data to file."""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[CONFLICT_SERVICE] Error saving {filepath}: {e}")
    
    # === FILE PINNING ===
    
    def pin_file(self, file_path: str, folder: str, reason: str = "user pinned") -> bool:
        """Pin a file to a specific folder."""
        self.pinned_files[file_path] = {
            "folder": folder,
            "timestamp": datetime.now().isoformat(),
            "reason": reason
        }
        self._save_json(self.pins_file, self.pinned_files)
        print(f"[CONFLICT_SERVICE] Pinned: {os.path.basename(file_path)} → {folder}")
        return True
    
    def unpin_file(self, file_path: str) -> bool:
        """Unpin a file, allowing automatic moves."""
        if file_path in self.pinned_files:
            del self.pinned_files[file_path]
            self._save_json(self.pins_file, self.pinned_files)
            print(f"[CONFLICT_SERVICE] Unpinned: {os.path.basename(file_path)}")
            return True
        return False
    
    def is_pinned(self, file_path: str) -> bool:
        """Check if a file is pinned."""
        return file_path in self.pinned_files
    
    def get_pinned_folder(self, file_path: str) -> Optional[str]:
        """Get the folder a file is pinned to, or None."""
        if file_path in self.pinned_files:
            return self.pinned_files[file_path].get("folder")
        return None
    
    def get_all_pinned(self) -> Dict[str, dict]:
        """Get all pinned files."""
        return self.pinned_files.copy()
    
    # === MANUAL OVERRIDE LEARNING ===
    
    def record_manual_move(self, file_path: str, from_folder: str, to_folder: str):
        """Record a manual file move as an override."""
        self.manual_overrides[file_path] = {
            "from_folder": from_folder,
            "to_folder": to_folder,
            "timestamp": datetime.now().isoformat()
        }
        self._save_json(self.overrides_file, self.manual_overrides)
        print(f"[CONFLICT_SERVICE] Recorded manual override: {os.path.basename(file_path)} ({from_folder} → {to_folder})")
    
    def has_manual_override(self, file_path: str) -> bool:
        """Check if a file has a manual override."""
        return file_path in self.manual_overrides
    
    def get_override_folder(self, file_path: str) -> Optional[str]:
        """Get the folder from manual override, or None."""
        if file_path in self.manual_overrides:
            return self.manual_overrides[file_path].get("to_folder")
        return None
    
    def clear_override(self, file_path: str):
        """Clear manual override for a file."""
        if file_path in self.manual_overrides:
            del self.manual_overrides[file_path]
            self._save_json(self.overrides_file, self.manual_overrides)
    
    # === SEMANTIC BOOKMARKS ===
    
    def create_bookmark(self, name: str, files: List[str], description: str = "", color: str = "#3b82f6") -> bool:
        """Create a semantic bookmark grouping."""
        self.semantic_bookmarks[name] = {
            "files": files,
            "description": description,
            "color": color,
            "created": datetime.now().isoformat()
        }
        self._save_json(self.bookmarks_file, self.semantic_bookmarks)
        print(f"[CONFLICT_SERVICE] Created bookmark: {name} ({len(files)} files)")
        return True
    
    def add_to_bookmark(self, bookmark_name: str, file_path: str) -> bool:
        """Add a file to an existing bookmark."""
        if bookmark_name in self.semantic_bookmarks:
            if file_path not in self.semantic_bookmarks[bookmark_name]["files"]:
                self.semantic_bookmarks[bookmark_name]["files"].append(file_path)
                self._save_json(self.bookmarks_file, self.semantic_bookmarks)
                return True
        return False
    
    def remove_from_bookmark(self, bookmark_name: str, file_path: str) -> bool:
        """Remove a file from a bookmark."""
        if bookmark_name in self.semantic_bookmarks:
            files = self.semantic_bookmarks[bookmark_name]["files"]
            if file_path in files:
                files.remove(file_path)
                self._save_json(self.bookmarks_file, self.semantic_bookmarks)
                return True
        return False
    
    def delete_bookmark(self, bookmark_name: str) -> bool:
        """Delete a semantic bookmark."""
        if bookmark_name in self.semantic_bookmarks:
            del self.semantic_bookmarks[bookmark_name]
            self._save_json(self.bookmarks_file, self.semantic_bookmarks)
            print(f"[CONFLICT_SERVICE] Deleted bookmark: {bookmark_name}")
            return True
        return False
    
    def get_bookmarks_for_file(self, file_path: str) -> List[str]:
        """Get all bookmarks that contain a file."""
        return [
            name for name, data in self.semantic_bookmarks.items()
            if file_path in data.get("files", [])
        ]
    
    def get_all_bookmarks(self) -> Dict[str, dict]:
        """Get all semantic bookmarks."""
        return self.semantic_bookmarks.copy()
    
    # === CONFLICT RESOLUTION ===
    
    def can_auto_move(self, file_path: str, target_folder: str) -> tuple[bool, str]:
        """
        Check if a file can be automatically moved.
        Returns (can_move, reason).
        """
        # Check if pinned
        if self.is_pinned(file_path):
            pinned_folder = self.get_pinned_folder(file_path)
            if pinned_folder != target_folder:
                return False, f"File is pinned to {os.path.basename(pinned_folder)}"
        
        # Check manual override
        if self.has_manual_override(file_path):
            override_folder = self.get_override_folder(file_path)
            if override_folder != target_folder:
                return False, f"User previously moved to {os.path.basename(override_folder)}"
        
        return True, "No conflicts"
    
    def should_confirm_move(self, file_path: str, target_folder: str) -> bool:
        """Check if user confirmation is needed before moving."""
        # Always confirm if file has manual override or is pinned
        return self.is_pinned(file_path) or self.has_manual_override(file_path)
