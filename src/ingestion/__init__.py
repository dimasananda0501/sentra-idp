"""
Media Ingestion Module
======================

Handles loading and preprocessing of various media formats:
- Images (JPG, PNG, etc.)
- PDFs (converted to images)
- Videos (best frame extraction)
"""

from src.ingestion.media_loader import load_image, load_pdf
from src.ingestion.video_proc import get_best_frame

__all__ = [
    "load_image",
    "load_pdf",
    "get_best_frame",
]
