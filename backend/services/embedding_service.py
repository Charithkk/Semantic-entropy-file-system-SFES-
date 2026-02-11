"""
SEFS Embedding Service
Handles loading the sentence-transformers model and generating embeddings.
"""

from sentence_transformers import SentenceTransformer
from config import Config
import numpy as np


class EmbeddingService:
    """Generates text embeddings using sentence-transformers."""

    def __init__(self):
        print(f"[EMBEDDING] Loading model: {Config.EMBEDDING_MODEL}...")
        self.model = SentenceTransformer(Config.EMBEDDING_MODEL)
        print("[EMBEDDING] Model loaded successfully!")

    def embed(self, text: str) -> np.ndarray:
        """Generate embedding for a single text string."""
        if not text or not text.strip():
            # Return zero vector for empty text
            return np.zeros(self.model.get_sentence_embedding_dimension())
        
        # Truncate very long texts to first 5000 chars for speed
        truncated = text[:5000]
        embedding = self.model.encode(truncated, show_progress_bar=False)
        return np.array(embedding)

    def embed_batch(self, texts: list) -> np.ndarray:
        """Generate embeddings for multiple texts."""
        if not texts:
            return np.array([])
        
        # Truncate each text
        truncated = [t[:5000] if t else "" for t in texts]
        embeddings = self.model.encode(truncated, show_progress_bar=False)
        return np.array(embeddings)

    @property
    def dimension(self) -> int:
        """Return embedding dimension."""
        return self.model.get_sentence_embedding_dimension()
