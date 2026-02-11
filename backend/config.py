"""
SEFS Configuration Module
Loads settings from .env file and provides centralized config access.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


class Config:
    """Centralized configuration for SEFS."""

    # Paths
    SEFS_ROOT: str = os.getenv("SEFS_ROOT", str(PROJECT_ROOT / "SEFS_ROOT"))

    # Embedding
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    # Clustering
    MIN_CLUSTER_SIZE: int = int(os.getenv("MIN_CLUSTER_SIZE", "2"))
    DISTANCE_THRESHOLD: float = float(os.getenv("DISTANCE_THRESHOLD", "1.5"))

    # Server
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "8000"))

    # WebSocket
    WS_PATH: str = os.getenv("WS_PATH", "/ws")

    # File processing
    SUPPORTED_EXTENSIONS: list = os.getenv(
        "SUPPORTED_EXTENSIONS", ".pdf,.txt"
    ).split(",")
    DEBOUNCE_DELAY: float = float(os.getenv("DEBOUNCE_DELAY", "2.0"))

    @classmethod
    def ensure_sefs_root(cls):
        """Create SEFS_ROOT if it doesn't exist."""
        os.makedirs(cls.SEFS_ROOT, exist_ok=True)
        print(f"[CONFIG] SEFS_ROOT: {cls.SEFS_ROOT}")

    @classmethod
    def summary(cls):
        """Print configuration summary."""
        print("=" * 50)
        print("  SEFS Configuration")
        print("=" * 50)
        print(f"  Root Directory : {cls.SEFS_ROOT}")
        print(f"  Embedding Model: {cls.EMBEDDING_MODEL}")
        print(f"  Distance Thresh: {cls.DISTANCE_THRESHOLD}")
        print(f"  Extensions     : {cls.SUPPORTED_EXTENSIONS}")
        print(f"  Server         : {cls.BACKEND_HOST}:{cls.BACKEND_PORT}")
        print("=" * 50)
