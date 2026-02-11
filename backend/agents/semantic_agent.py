"""
SEFS Semantic Agent
Responsible for text extraction and embedding generation.
This is the first agent in the pipeline: File → Text → Embedding.
"""

from services.embedding_service import EmbeddingService
from services.file_service import FileService
from services.vector_store import VectorStore
import numpy as np


class SemanticAgent:
    """
    Extracts text from files and generates semantic embeddings.
    
    Pipeline:
        1. Receive file path
        2. Extract text content
        3. Generate embedding
        4. Store in vector store
    """

    def __init__(self, embedding_service: EmbeddingService, vector_store: VectorStore):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        print("[SEMANTIC_AGENT] Initialized")

    def process_file(self, file_path: str) -> bool:
        """
        Process a single file: extract text → generate embedding → store.
        
        Returns:
            True if successfully processed, False otherwise.
        """
        # Check if file is supported
        if not FileService.is_supported(file_path):
            print(f"[SEMANTIC_AGENT] Skipping unsupported file: {file_path}")
            return False

        # Step 1: Extract text
        text = FileService.extract_text(file_path)
        if not text.strip():
            print(f"[SEMANTIC_AGENT] No text extracted from: {file_path}")
            # Still store with zero embedding so it shows up
            zero_emb = np.zeros(self.embedding_service.dimension)
            self.vector_store.add(file_path, zero_emb, "")
            return True

        # Step 2: Generate embedding
        embedding = self.embedding_service.embed(text)

        # Step 3: Store in vector store
        self.vector_store.add(file_path, embedding, text)

        print(f"[SEMANTIC_AGENT] Processed: {file_path}")
        return True

    def remove_file(self, file_path: str):
        """Remove a file's data from the vector store."""
        removed = self.vector_store.remove(file_path)
        if removed:
            print(f"[SEMANTIC_AGENT] Removed: {file_path}")

    def update_file_path(self, old_path: str, new_path: str):
        """Update a file's path in the vector store (after move/rename)."""
        self.vector_store.rename(old_path, new_path)
        print(f"[SEMANTIC_AGENT] Path updated: {old_path} → {new_path}")
