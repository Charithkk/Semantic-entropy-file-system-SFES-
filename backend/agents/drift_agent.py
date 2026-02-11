"""
SEFS Drift Agent (Optional)
Detects semantic drift in files and triggers reclustering when content changes.
"""

import numpy as np
from services.vector_store import VectorStore
from services.embedding_service import EmbeddingService
from services.file_service import FileService


class DriftAgent:
    """
    Detects when a file's content has changed significantly enough
    to warrant reclustering.
    
    Compares old and new embeddings using cosine similarity.
    If similarity drops below a threshold, triggers reclustering.
    """

    def __init__(self, embedding_service: EmbeddingService, vector_store: VectorStore):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.drift_threshold: float = 0.8  # Cosine similarity threshold
        print("[DRIFT_AGENT] Initialized")

    def check_drift(self, file_path: str) -> bool:
        """
        Check if a file's content has drifted significantly.
        
        Returns:
            True if drift detected (content changed), False otherwise.
        """
        # Get stored embedding
        stored = self.vector_store.get(file_path)
        if stored is None:
            # New file, always process
            return True

        old_embedding = stored["embedding"]

        # Extract current text and generate new embedding
        text = FileService.extract_text(file_path)
        if not text.strip():
            return False

        new_embedding = self.embedding_service.embed(text)

        # Calculate cosine similarity
        similarity = self._cosine_similarity(old_embedding, new_embedding)
        
        has_drifted = similarity < self.drift_threshold
        
        if has_drifted:
            print(f"[DRIFT_AGENT] Drift detected for {file_path} "
                  f"(similarity: {similarity:.3f})")
        
        return has_drifted

    @staticmethod
    def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return float(np.dot(a, b) / (norm_a * norm_b))
