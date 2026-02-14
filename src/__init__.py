"""
Sentra-IDP: Intelligent Document Processing
============================================

A hybrid AI system for extracting structured information from
documents, images, and videos.
"""

__version__ = "1.0.0"
__author__ = "Sentra-IDP Team"
__email__ = "contact@sentra-idp.com"

from src import config
from src.schemas.output import ExtractionResult, BoundingBox, Entity, TextBlock, QAResult

__all__ = [
    "config",
    "ExtractionResult",
    "BoundingBox",
    "Entity",
    "TextBlock",
    "QAResult",
]
