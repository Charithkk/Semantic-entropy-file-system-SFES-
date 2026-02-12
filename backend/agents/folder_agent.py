"""
SEFS Folder Agent
Responsible for creating semantic folders and moving files into them.
"""

import os
import shutil
from pathlib import Path
from typing import Dict, Set, Optional, List
from config import Config


class FolderAgent:
    """
    Creates semantic folders and moves files into the correct cluster folders.
    
    This agent:
        1. Creates folders named after cluster labels
        2. Moves files into their assigned cluster folder
        3. Cleans up empty folders
        4. Respects pinned files and manual overrides
    """

    def __init__(self, conflict_service=None):
        self._managed_folders: Set[str] = set()
        self._move_in_progress: Set[str] = set()  # Paths currently being moved
        self.conflict_service = conflict_service
        self.pending_moves: List[dict] = []  # Moves that need confirmation
        print("[FOLDER_AGENT] Initialized")

    @property
    def move_in_progress(self) -> Set[str]:
        """Get the set of file paths currently being moved."""
        return self._move_in_progress.copy()

    def organize_files(
        self,
        labels: Dict[str, int],
        cluster_names: Dict[int, str]
    ) -> Dict[str, str]:
        """
        Organize files into cluster folders.
        
        Args:
            labels: file_path → cluster_label mapping
            cluster_names: cluster_label → folder_name mapping
            
        Returns:
            Dictionary of old_path → new_path for moved files
        """
        if not labels:
            return {}

        root = Config.SEFS_ROOT
        moved_files = {}

        # Step 1: Create cluster folders
        for label, name in cluster_names.items():
            folder_name = self._sanitize_folder_name(name)
            folder_path = os.path.join(root, folder_name)
            if not os.path.exists(folder_path):
                os.makedirs(folder_path, exist_ok=True)
                self._managed_folders.add(folder_path)
                print(f"[FOLDER_AGENT] Created folder: {folder_name}")

        # Step 2: Move files to their cluster folders
        for file_path, label in labels.items():
            if not os.path.exists(file_path):
                continue

            cluster_name = cluster_names.get(label, f"Cluster_{label}")
            folder_name = self._sanitize_folder_name(cluster_name)
            target_dir = os.path.join(root, folder_name)
            file_name = os.path.basename(file_path)
            target_path = os.path.join(target_dir, file_name)

            # Debug path comparison
            current_dir = os.path.dirname(file_path)
            norm_current = os.path.normpath(current_dir)
            norm_target = os.path.normpath(target_dir)
            
            if norm_current == norm_target:
                print(f"[FOLDER_AGENT] Skipping {file_name} (Already in {os.path.basename(norm_target)})")
                continue
            # Check for conflicts if conflict service is available
            if self.conflict_service:
                can_move, reason = self.conflict_service.can_auto_move(file_path, target_dir)
                if not can_move:
                    print(f"[FOLDER_AGENT] ⚠️  Cannot auto-move {file_name}: {reason}")
                    # Add to pending moves for user confirmation
                    self.pending_moves.append({
                        "file_path": file_path,
                        "from_folder": norm_current,
                        "to_folder": norm_target,
                        "reason": reason,
                        "file_name": file_name
                    })
                    continue
            print(f"[FOLDER_AGENT] Plan: Move {file_name} from {os.path.basename(norm_current)} -> {os.path.basename(norm_target)}")

            # Skip if target already exists (avoid overwrite)
            if os.path.exists(target_path):
                # Add suffix to avoid collision
                stem = Path(file_name).stem
                ext = Path(file_name).suffix
                counter = 1
                while os.path.exists(target_path):
                    target_path = os.path.join(target_dir, f"{stem}_{counter}{ext}")
                    counter += 1

            # Move the file
            try:
                self._move_in_progress.add(file_path)
                self._move_in_progress.add(target_path)
                
                shutil.move(file_path, target_path)
                moved_files[file_path] = target_path
                print(f"[FOLDER_AGENT] Moved: {file_name} → {folder_name}/")
                
            except Exception as e:
                print(f"[FOLDER_AGENT] Error moving {file_name}: {e}")
            finally:
                # Small delay before removing from in_progress
                # to let the watcher's debounce handle it
                pass

        # Step 3: Clean up empty folders (except root)
        self._cleanup_empty_folders(root)

        # Clear move_in_progress after a delay (handled by caller)
        return moved_files

    def clear_move_flags(self):
        """Clear all move-in-progress flags."""
        self._move_in_progress.clear()

    def is_move_in_progress(self, file_path: str) -> bool:
        """Check if a file move is currently in progress for this path."""
        normalized = os.path.normpath(file_path)
        return any(
            os.path.normpath(p) == normalized
            for p in self._move_in_progress
        )

    def _sanitize_folder_name(self, name: str) -> str:
        """Sanitize a string to be a valid folder name."""
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        sanitized = name
        for char in invalid_chars:
            sanitized = sanitized.replace(char, "_")
        
        # Remove leading/trailing whitespace and dots
        sanitized = sanitized.strip(". ")
        
        # Fallback
        if not sanitized:
            sanitized = "Uncategorized"
        
        return sanitized

    def _cleanup_empty_folders(self, root: str):
        """Remove empty folders within SEFS_ROOT."""
        try:
            for item in os.listdir(root):
                item_path = os.path.join(root, item)
                if os.path.isdir(item_path):
                    if not os.listdir(item_path):
                        os.rmdir(item_path)
                        self._managed_folders.discard(item_path)
                        print(f"[FOLDER_AGENT] Removed empty folder: {item}")
        except Exception as e:
            print(f"[FOLDER_AGENT] Cleanup error: {e}")

    def get_managed_folders(self) -> list:
        """Return list of folders managed by SEFS."""
        return [f for f in self._managed_folders if os.path.exists(f)]
