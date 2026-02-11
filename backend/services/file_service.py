"""
SEFS File Service
Handles file text extraction from PDF and TXT files.
"""

import os
from pathlib import Path
from config import Config


class FileService:
    """Extracts text content from supported file types."""

    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extract text from a file based on its extension.
        Supports: .txt, .pdf, .docx
        """
        ext = Path(file_path).suffix.lower()

        if ext == ".txt":
            return FileService._extract_txt(file_path)
        elif ext == ".pdf":
            return FileService._extract_pdf(file_path)
        elif ext == ".docx":
            return FileService._extract_docx(file_path)
        else:
            print(f"[FILE_SERVICE] Unsupported extension: {ext}")
            return ""

    @staticmethod
    def _extract_txt(file_path: str) -> str:
        """Extract text from a .txt file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            print(f"[FILE_SERVICE] Extracted {len(text)} chars from TXT: {Path(file_path).name}")
            return text
        except Exception as e:
            print(f"[FILE_SERVICE] Error reading TXT {file_path}: {e}")
            return ""

    @staticmethod
    def _extract_pdf(file_path: str) -> str:
        """Extract text from a .pdf file using PyMuPDF."""
        try:
            import fitz  # PyMuPDF
            text = ""
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
            print(f"[FILE_SERVICE] Extracted {len(text)} chars from PDF: {Path(file_path).name}")
            return text
        except Exception as e:
            print(f"[FILE_SERVICE] Error reading PDF {file_path}: {e}")
            return ""

    @staticmethod
    def _extract_docx(file_path: str) -> str:
        """Extract text from a .docx file using python-docx."""
        try:
            from docx import Document
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            print(f"[FILE_SERVICE] Extracted {len(text)} chars from DOCX: {Path(file_path).name}")
            return text
        except Exception as e:
            print(f"[FILE_SERVICE] Error reading DOCX {file_path}: {e}")
            return ""

    @staticmethod
    def is_supported(file_path: str) -> bool:
        """Check if a file has a supported extension."""
        ext = Path(file_path).suffix.lower()
        return ext in Config.SUPPORTED_EXTENSIONS

    @staticmethod
    def get_file_size(file_path: str) -> int:
        """Get file size in bytes."""
        try:
            return os.path.getsize(file_path)
        except OSError:
            return 0
