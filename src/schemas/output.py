"""
Output Schemas for Sentra-IDP
==============================

Pydantic models for type-safe and validated extraction results.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict
from datetime import datetime


class BoundingBox(BaseModel):
    """
    Represents a rectangular bounding box in an image.
    
    Coordinates are in [x_min, y_min, x_max, y_max] format.
    """
    model_config = ConfigDict(frozen=True)
    
    x_min: int = Field(..., description="Left edge x-coordinate")
    y_min: int = Field(..., description="Top edge y-coordinate")
    x_max: int = Field(..., description="Right edge x-coordinate")
    y_max: int = Field(..., description="Bottom edge y-coordinate")
    
    @field_validator('x_min', 'y_min', 'x_max', 'y_max')
    @classmethod
    def validate_coordinates(cls, v: int) -> int:
        """Ensure coordinates are non-negative."""
        if v < 0:
            raise ValueError("Coordinates must be non-negative")
        return v
    
    @property
    def width(self) -> int:
        """Calculate bounding box width."""
        return self.x_max - self.x_min
    
    @property
    def height(self) -> int:
        """Calculate bounding box height."""
        return self.y_max - self.y_min
    
    @property
    def area(self) -> int:
        """Calculate bounding box area."""
        return self.width * self.height
    
    @property
    def center(self) -> tuple[int, int]:
        """Calculate center point of bounding box."""
        return (
            (self.x_min + self.x_max) // 2,
            (self.y_min + self.y_max) // 2
        )
    
    def to_list(self) -> List[int]:
        """Convert to list format [x_min, y_min, x_max, y_max]."""
        return [self.x_min, self.y_min, self.x_max, self.y_max]


class Entity(BaseModel):
    """
    Represents a named entity extracted from the document.
    
    Examples: PERSON, DATE, ORGANIZATION, MONEY, etc.
    """
    model_config = ConfigDict(frozen=True)
    
    entity_type: str = Field(..., description="Type of entity (e.g., PERSON, DATE)")
    text: str = Field(..., description="Extracted text of the entity")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score [0-1]")
    bbox: Optional[BoundingBox] = Field(None, description="Bounding box if available")
    
    @field_validator('entity_type')
    @classmethod
    def validate_entity_type(cls, v: str) -> str:
        """Ensure entity type is uppercase."""
        return v.upper()


class TextBlock(BaseModel):
    """
    Represents a block of text with its location in the document.
    """
    model_config = ConfigDict(frozen=True)
    
    text: str = Field(..., description="Extracted text content")
    bbox: BoundingBox = Field(..., description="Location of text block")
    confidence: float = Field(1.0, ge=0.0, le=1.0, description="OCR confidence score")
    block_type: Optional[str] = Field(None, description="Type of block (e.g., TITLE, PARAGRAPH)")
    
    @property
    def word_count(self) -> int:
        """Count words in the text block."""
        return len(self.text.split())


class QAResult(BaseModel):
    """
    Represents a question-answer pair from Visual Question Answering.
    """
    model_config = ConfigDict(frozen=True)
    
    question: str = Field(..., description="The question asked")
    answer: str = Field(..., description="The generated answer")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score [0-1]")
    context: Optional[str] = Field(None, description="Additional context used for answering")


class ProcessingMetadata(BaseModel):
    """
    Metadata about the processing operation.
    """
    model_config = ConfigDict(frozen=True)
    
    timestamp: datetime = Field(default_factory=datetime.now, description="Processing timestamp")
    processing_time: float = Field(..., description="Time taken to process (seconds)")
    model_name: Optional[str] = Field(None, description="Name of the AI model used")
    mock_mode: bool = Field(False, description="Whether mock mode was used")
    image_dimensions: Optional[tuple[int, int]] = Field(None, description="Image (width, height)")


class ExtractionResult(BaseModel):
    """
    Main output schema for document extraction results.
    
    This is the standardized JSON response returned by Sentra-IDP.
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "filename": "invoice_2024.pdf",
                "extracted_data": {
                    "entities": [
                        {"entity_type": "DATE", "text": "2024-01-15", "confidence": 0.95}
                    ],
                    "text_blocks": [
                        {
                            "text": "Invoice #12345",
                            "bbox": {"x_min": 100, "y_min": 50, "x_max": 300, "y_max": 80},
                            "confidence": 0.98
                        }
                    ],
                    "qa_results": [
                        {
                            "question": "What is the invoice number?",
                            "answer": "12345",
                            "confidence": 0.92
                        }
                    ]
                },
                "confidence_score": 0.95,
                "processing_time": 2.34
            }
        }
    )
    
    filename: str = Field(..., description="Name of the processed file")
    extracted_data: Dict[str, Any] = Field(
        ...,
        description="Dictionary containing extracted entities, text blocks, and QA results"
    )
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Overall confidence score for the extraction"
    )
    processing_time: float = Field(
        ...,
        ge=0.0,
        description="Total processing time in seconds"
    )
    metadata: Optional[ProcessingMetadata] = Field(
        None,
        description="Additional processing metadata"
    )
    
    @field_validator('confidence_score')
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        """Round confidence to 4 decimal places."""
        return round(v, 4)
    
    @field_validator('processing_time')
    @classmethod
    def validate_processing_time(cls, v: float) -> float:
        """Round processing time to 2 decimal places."""
        return round(v, 2)
    
    def get_entities(self) -> List[Entity]:
        """Extract and validate entity objects."""
        entities_data = self.extracted_data.get("entities", [])
        return [Entity(**entity) for entity in entities_data]
    
    def get_text_blocks(self) -> List[TextBlock]:
        """Extract and validate text block objects."""
        blocks_data = self.extracted_data.get("text_blocks", [])
        return [TextBlock(**block) for block in blocks_data]
    
    def get_qa_results(self) -> List[QAResult]:
        """Extract and validate QA result objects."""
        qa_data = self.extracted_data.get("qa_results", [])
        return [QAResult(**qa) for qa in qa_data]
    
    def to_json(self, **kwargs) -> str:
        """Convert to JSON string with custom formatting."""
        return self.model_dump_json(indent=2, **kwargs)
    
    def summary(self) -> str:
        """Generate a human-readable summary of the extraction."""
        entities = self.get_entities()
        text_blocks = self.get_text_blocks()
        qa_results = self.get_qa_results()
        
        summary_lines = [
            f"File: {self.filename}",
            f"Confidence: {self.confidence_score:.2%}",
            f"Processing Time: {self.processing_time}s",
            f"\nExtracted Components:",
            f"  - Entities: {len(entities)}",
            f"  - Text Blocks: {len(text_blocks)}",
            f"  - QA Results: {len(qa_results)}",
        ]
        
        return "\n".join(summary_lines)


# ============================================================================
# Helper Functions for Creating Results
# ============================================================================

def create_extraction_result(
    filename: str,
    entities: List[Dict[str, Any]] = None,
    text_blocks: List[Dict[str, Any]] = None,
    qa_results: List[Dict[str, Any]] = None,
    confidence_score: float = 1.0,
    processing_time: float = 0.0,
    **kwargs
) -> ExtractionResult:
    """
    Helper function to create an ExtractionResult with proper validation.
    
    Args:
        filename: Name of the processed file
        entities: List of entity dictionaries
        text_blocks: List of text block dictionaries
        qa_results: List of QA result dictionaries
        confidence_score: Overall confidence score
        processing_time: Processing time in seconds
        **kwargs: Additional metadata
    
    Returns:
        Validated ExtractionResult instance
    """
    extracted_data = {
        "entities": entities or [],
        "text_blocks": text_blocks or [],
        "qa_results": qa_results or [],
    }
    
    return ExtractionResult(
        filename=filename,
        extracted_data=extracted_data,
        confidence_score=confidence_score,
        processing_time=processing_time,
        **kwargs
    )
