"""
SEFS Vector Store
In-memory storage for file embeddings and metadata.
Thread-safe dictionary mapping file paths to their embeddings and text.
"""

import threading
import numpy as np
from typing import Dict, Optional, Tuple, List


class VectorStore:
    """Thread-safe in-memory vector store for file embeddings."""

    def __init__(self):
        self._lock = threading.Lock()
        # file_path -> {"embedding": np.ndarray, "text": str}
        self._store: Dict[str, dict] = {}

    def add(self, file_path: str, embedding: np.ndarray, text: str = ""):
        """Add or update an embedding for a file."""
        with self._lock:
            self._store[file_path] = {
                "embedding": embedding,
                "text": text
            }

    def remove(self, file_path: str) -> bool:
        """Remove a file's embedding. Returns True if it existed."""
        with self._lock:
            if file_path in self._store:
                del self._store[file_path]
                return True
            return False

    def rename(self, old_path: str, new_path: str):
        """Rename a file's entry in the store."""
        with self._lock:
            if old_path in self._store:
                self._store[new_path] = self._store.pop(old_path)

    def get(self, file_path: str) -> Optional[dict]:
        """Get embedding data for a file."""
        with self._lock:
            return self._store.get(file_path)

    def get_all_embeddings(self) -> Tuple[List[str], np.ndarray]:
        """
        Return all file paths and their embeddings as a matrix.
        Returns: (file_paths, embeddings_matrix)
        """
        with self._lock:
            if not self._store:
                return [], np.array([])
            
            paths = list(self._store.keys())
            embeddings = np.array([self._store[p]["embedding"] for p in paths])
            return paths, embeddings

    def get_text(self, file_path: str) -> str:
        """Get extracted text for a file."""
        with self._lock:
            data = self._store.get(file_path)
            return data["text"] if data else ""

    def has(self, file_path: str) -> bool:
        """Check if a file exists in the store."""
        with self._lock:
            return file_path in self._store

    @property
    def count(self) -> int:
        """Number of files in the store."""
        with self._lock:
            return len(self._store)

    def clear(self):
        """Clear all entries."""
        with self._lock:
            self._store.clear()
