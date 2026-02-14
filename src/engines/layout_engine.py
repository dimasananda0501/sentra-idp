"""
Layout Engine Module
====================

Wrapper for Microsoft's LayoutLMv3 model for document layout analysis.

LayoutLMv3 is a multimodal pre-trained model that can:
- Detect text regions
- Classify document layout components (title, paragraph, table, etc.)
- Extract structured information from documents
"""

from typing import Dict, Any, List
from PIL import Image
import random
import pytesseract

from src.engines.base import BaseEngine
from src.config import LAYOUT_MODEL_ID, DEVICE, MOCK_TEXT_BLOCKS, TESSERACT_PATH

# Configure pytesseract path
if TESSERACT_PATH.exists():
    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_PATH)


class LayoutEngine(BaseEngine):
    """
    LayoutLMv3-based engine for document layout analysis.
    
    In production mode, loads and runs microsoft/layoutlmv3-base.
    In mock mode, returns realistic dummy data for testing.
    """
    
    def __init__(self, mock_mode: bool = True, **kwargs):
        """
        Initialize Layout Engine.
        
        Args:
            mock_mode: If True, use mock data; if False, load real model
            **kwargs: Additional configuration
        """
        super().__init__(mock_mode=mock_mode, **kwargs)
    
    def _load_model(self) -> None:
        """
        Load LayoutLMv3 model for production use.
        """
        try:
            from transformers import (
                LayoutLMv3Processor,
                LayoutLMv3ForTokenClassification
            )
            import torch
            
            print(f"Loading {LAYOUT_MODEL_ID}...")
            
            # Load processor and model
            self._processor = LayoutLMv3Processor.from_pretrained(
                LAYOUT_MODEL_ID,
                apply_ocr=True  # Enable built-in OCR
            )
            
            # Load model with optimizations for CPU
            self._model = LayoutLMv3ForTokenClassification.from_pretrained(
                LAYOUT_MODEL_ID,
                torch_dtype=torch.float32,  # Use float32 for CPU
                low_cpu_mem_usage=True
            )
            
            # Move to device (no need to call .to() explicitly)
            if DEVICE != "cpu":
                self._model = self._model.to(DEVICE)
            self._model.eval()
            
            print(f"LayoutLMv3 loaded successfully on {DEVICE}")
            
        except ImportError as e:
            print(f"❌ Critical Error: Missing dependencies for LayoutEngine. {e}")
            print("Please run: pip install -r requirements.txt")
            raise
        except Exception as e:
            print(f"❌ Error loading LayoutLMv3: {e}")
            raise
    
    def _process_real(self, image: Image.Image, **kwargs) -> Dict[str, Any]:
        """
        Process image using LayoutLMv3 model.
        """
        import torch
        
        try:
            # Prepare inputs
            encoding = self._processor(
                image,
                return_tensors="pt",
                truncation=True,
                max_length=512
            )
            
            # Store original encoding for word extraction
            input_ids = encoding['input_ids'].clone()
            
            # Move to device
            encoding = {k: v.to(DEVICE) for k, v in encoding.items()}
            
            # Run inference
            with torch.no_grad():
                outputs = self._model(**encoding)
            
            # Get predictions
            predictions = outputs.logits.argmax(-1).squeeze().tolist()
            
            # Extract bounding boxes
            boxes = encoding['bbox'].squeeze().tolist()
            
            # Decode tokens to words
            # input_ids is [batch_size, seq_len], we take the first batch
            token_ids = input_ids.squeeze().tolist()
            
            # Handle single token case
            if not isinstance(token_ids, list):
                token_ids = [token_ids]
            if not isinstance(predictions, list):
                predictions = [predictions]
            if not isinstance(boxes[0], list):
                boxes = [boxes]
            
            # Decode each token
            words = []
            for token_id in token_ids:
                word = self._processor.tokenizer.decode([token_id], skip_special_tokens=False)
                words.append(word)
            
            # Process results
            text_blocks = []
            width, height = image.size
            
            for idx, (word, box, pred) in enumerate(zip(words, boxes, predictions)):
                # Skip special tokens and padding
                if word.strip() and word not in ['[CLS]', '[SEP]', '[PAD]', '<s>', '</s>']:
                    # Convert normalized box [0-1000] to image coordinates
                    text_blocks.append({
                        "text": word.strip(),
                        "bbox": {
                            "x_min": int(box[0] * width / 1000),
                            "y_min": int(box[1] * height / 1000),
                            "x_max": int(box[2] * width / 1000),
                            "y_max": int(box[3] * height / 1000)
                        },
                        "label": self._model.config.id2label.get(pred, "UNKNOWN"),
                        "confidence": 0.95  # Placeholder
                    })
            
            # Aggregate into larger blocks
            aggregated_blocks = self._aggregate_blocks(text_blocks)
            
            return {
                "text_blocks": aggregated_blocks,
                "total_blocks": len(aggregated_blocks),
                "model": LAYOUT_MODEL_ID
            }
            
        except Exception as e:
            print(f"❌ Error in LayoutEngine processing: {e}")
            print("Falling back to mock mode...")
            return self._process_mock(image, **kwargs)
    
    def _process_mock(self, image: Image.Image, **kwargs) -> Dict[str, Any]:
        """
        Generate mock layout analysis results.
        
        Args:
            image: Input PIL Image
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with mock layout analysis data
        """
        width, height = image.size
        
        # Generate realistic mock text blocks
        mock_blocks = []
        
        for i, block_template in enumerate(MOCK_TEXT_BLOCKS):
            # Scale bounding boxes based on image size
            scale_x = width / 800  # Assume template is for 800px width
            scale_y = height / 1000  # Assume template is for 1000px height
            
            bbox = block_template["bbox"]
            scaled_bbox = {
                "x_min": int(bbox[0] * scale_x),
                "y_min": int(bbox[1] * scale_y),
                "x_max": int(bbox[2] * scale_x),
                "y_max": int(bbox[3] * scale_y)
            }
            
            mock_blocks.append({
                "text": block_template["text"],
                "bbox": scaled_bbox,
                "confidence": random.uniform(0.85, 0.98),
                "block_type": self._infer_block_type(block_template["text"])
            })
        
        # Add some additional random blocks
        for i in range(3):
            mock_blocks.append({
                "text": f"Additional text block {i+1}",
                "bbox": {
                    "x_min": random.randint(50, width-250),
                    "y_min": random.randint(300, height-100),
                    "x_max": random.randint(width-200, width-50),
                    "y_max": random.randint(height-80, height-20)
                },
                "confidence": random.uniform(0.75, 0.95),
                "block_type": random.choice(["PARAGRAPH", "LIST_ITEM", "CAPTION"])
            })
        
        return {
            "text_blocks": mock_blocks,
            "total_blocks": len(mock_blocks),
            "model": "mock_layoutlmv3",
            "layout_analysis": {
                "has_title": True,
                "has_tables": False,
                "has_images": False,
                "column_count": 1
            }
        }
    
    def _infer_block_type(self, text: str) -> str:
        """
        Infer block type from text content.
        
        Args:
            text: Text content
            
        Returns:
            Block type label
        """
        text_lower = text.lower()
        
        if any(kw in text_lower for kw in ["invoice", "receipt", "bill"]):
            return "TITLE"
        elif any(kw in text_lower for kw in ["total", "amount", "price"]):
            return "KEY_VALUE"
        elif ":" in text:
            return "KEY_VALUE"
        elif len(text) < 50:
            return "CAPTION"
        else:
            return "PARAGRAPH"
    
    def _aggregate_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """
        Aggregate small text blocks into larger meaningful units.
        
        Args:
            blocks: List of individual text blocks
            
        Returns:
            List of aggregated blocks
        """
        # Simple aggregation logic
        # In production, this would use spatial proximity and semantic similarity
        
        if not blocks:
            return []
        
        # Sort by y-coordinate (top to bottom)
        sorted_blocks = sorted(blocks, key=lambda b: b["bbox"]["y_min"])
        
        aggregated = []
        current_line = [sorted_blocks[0]]
        
        for block in sorted_blocks[1:]:
            # Check if blocks are on the same line (y-coordinate proximity)
            prev_y = current_line[-1]["bbox"]["y_min"]
            curr_y = block["bbox"]["y_min"]
            
            if abs(curr_y - prev_y) < 20:  # Same line threshold
                current_line.append(block)
            else:
                # Aggregate current line
                aggregated.append(self._merge_blocks(current_line))
                current_line = [block]
        
        # Don't forget the last line
        if current_line:
            aggregated.append(self._merge_blocks(current_line))
        
        return aggregated
    
    def _merge_blocks(self, blocks: List[Dict]) -> Dict:
        """
        Merge multiple blocks into a single block.
        
        Args:
            blocks: List of blocks to merge
            
        Returns:
            Merged block dictionary
        """
        if len(blocks) == 1:
            return blocks[0]
        
        # Merge text
        merged_text = " ".join(b["text"] for b in blocks)
        
        # Calculate bounding box
        x_min = min(b["bbox"]["x_min"] for b in blocks)
        y_min = min(b["bbox"]["y_min"] for b in blocks)
        x_max = max(b["bbox"]["x_max"] for b in blocks)
        y_max = max(b["bbox"]["y_max"] for b in blocks)
        
        # Average confidence
        avg_confidence = sum(b.get("confidence", 1.0) for b in blocks) / len(blocks)
        
        return {
            "text": merged_text,
            "bbox": {
                "x_min": x_min,
                "y_min": y_min,
                "x_max": x_max,
                "y_max": y_max
            },
            "confidence": avg_confidence,
            "label": blocks[0].get("label", "MERGED")
        }
