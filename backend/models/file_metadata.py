"""
SEFS File Metadata Model
Pydantic models for file metadata used across the system.
"""

from pydantic import BaseModel
from typing import Optional, List


class FileMetadata(BaseModel):
    """Metadata for a single file tracked by SEFS."""
    file_name: str
    file_path: str
    original_path: str
    current_folder: str
    cluster_label: int = -1
    cluster_name: str = "unclustered"
    x: float = 0.0
    y: float = 0.0
    extension: str = ""
    size_bytes: int = 0
    text_preview: str = ""


class SEFSState(BaseModel):
    """Complete SEFS state sent via WebSocket."""
    files: List[FileMetadata] = []
    clusters: List[dict] = []
    total_files: int = 0
    total_clusters: int = 0
    timestamp: str = ""
