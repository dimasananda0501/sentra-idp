"""
VQA Engine Module
=================

Wrapper for Microsoft's Florence-2 model for Visual Question Answering.

Florence-2 is a foundation vision model that can:
- Answer questions about images
- Generate image captions
- Detect objects and regions
- Perform OCR and document understanding
"""

from typing import Dict, Any, List, Optional
from PIL import Image
import random

from src.engines.base import BaseEngine
from src.config import VQA_MODEL_ID, DEVICE, MOCK_QA_RESULTS, MOCK_ENTITIES


class _SimpleProcessor:
    """
    Lightweight fallback processor that wraps a tokenizer and
    image_processor, providing the __call__ and batch_decode interface
    expected by the VQAEngine inference code.
    """
    def __init__(self, image_processor, tokenizer):
        self.image_processor = image_processor
        self.tokenizer = tokenizer

    def __call__(self, text=None, images=None, return_tensors=None, **kwargs):
        result = {}
        if images is not None:
            pixel_values = self.image_processor(
                images, return_tensors=return_tensors
            )["pixel_values"]
            result["pixel_values"] = pixel_values
        if text is not None:
            tok_out = self.tokenizer(
                text, return_tensors=return_tensors, **kwargs
            )
            result.update(tok_out)
        return result

    def batch_decode(self, *args, **kwargs):
        return self.tokenizer.batch_decode(*args, **kwargs)


class VQAEngine(BaseEngine):
    """
    Florence-2-based engine for Visual Question Answering.
    
    In production mode, loads and runs microsoft/Florence-2-base.
    In mock mode, returns realistic dummy data for testing.
    """
    
    def __init__(self, mock_mode: bool = True, **kwargs):
        """
        Initialize VQA Engine.
        
        Args:
            mock_mode: If True, use mock data; if False, load real model
            **kwargs: Additional configuration
        """
        super().__init__(mock_mode=mock_mode, **kwargs)
    
    def _load_model(self) -> None:
        """
        Load Florence-2 model for production use.
        Requires transformers==4.49.0 (pinned for Florence-2 compatibility).
        """
        try:
            from transformers import AutoProcessor, AutoModelForCausalLM
            import torch
            
            print(f"Loading {VQA_MODEL_ID}...")
            
            # Load processor (works correctly with transformers==4.49.0)
            self._processor = AutoProcessor.from_pretrained(
                VQA_MODEL_ID,
                trust_remote_code=True
            )
            
            # Load model
            self._model = AutoModelForCausalLM.from_pretrained(
                VQA_MODEL_ID,
                torch_dtype=torch.float32,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )
            
            # Move to device (no need to call .to() explicitly for CPU)
            if DEVICE != "cpu":
                self._model = self._model.to(DEVICE)
            self._model.eval()
            
            print(f"Florence-2 loaded successfully on {DEVICE}")
            
        except ImportError as e:
            print(f"❌ Missing dependencies: {e}")
            print("Please run: pip install -r requirements.txt")
            raise
        except Exception as e:
            print(f"❌ Error loading Florence-2: {e}")
            raise
    
    def _process_real(
        self,
        image: Image.Image,
        questions: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Process image using Florence-2 model.
        """
        import torch
        
        try:
            if questions is None:
                # Default questions for document understanding
                questions = [
                    "What type of document is this?",
                    "What is the main subject of this document?",
                    "Are there any dates mentioned?",
                    "Are there any monetary amounts?",
                    "What is the document number or ID?"
                ]
            
            qa_results = []
            entities = []
            
            for question in questions:
                # Prepare prompt
                prompt = f"<QA> {question}"
                
                # Process inputs
                inputs = self._processor(
                    text=prompt,
                    images=image,
                    return_tensors="pt"
                )
                
                # Move to device
                inputs = {k: v.to(DEVICE) for k, v in inputs.items()}
                
                # Generate answer
                with torch.no_grad():
                    generated_ids = self._model.generate(
                        **inputs,
                        max_new_tokens=100,
                        num_beams=3,
                        early_stopping=True
                    )
                
                # Decode answer
                generated_text = self._processor.batch_decode(
                    generated_ids,
                    skip_special_tokens=True
                )[0]
                
                # Parse answer (Florence-2 returns structured output)
                answer = self._parse_florence_output(generated_text)
                
                qa_results.append({
                    "question": question,
                    "answer": answer,
                    "confidence": 0.90  # Placeholder
                })
                
                # Extract entities from answers
                detected_entities = self._extract_entities_from_answer(
                    question, answer
                )
                entities.extend(detected_entities)
            
            # Also run caption task
            caption_prompt = "<CAPTION>"
            caption_inputs = self._processor(
                text=caption_prompt,
                images=image,
                return_tensors="pt"
            )
            caption_inputs = {k: v.to(DEVICE) for k, v in caption_inputs.items()}
            
            with torch.no_grad():
                caption_ids = self._model.generate(**caption_inputs, max_new_tokens=50)
            
            caption = self._processor.batch_decode(
                caption_ids,
                skip_special_tokens=True
            )[0]
            
            return {
                "qa_results": qa_results,
                "entities": entities,
                "caption": caption,
                "model": VQA_MODEL_ID
            }

        except Exception as e:
            print(f"❌ Error in VQAEngine processing: {e}")
            print("Falling back to mock mode...")
            return self._process_mock(image, questions=questions, **kwargs)
    
    def _process_mock(
        self,
        image: Image.Image,
        questions: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate mock VQA results.
        
        Args:
            image: Input PIL Image
            questions: Optional list of questions to answer
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with mock VQA data
        """
        # Use provided questions or default ones
        if questions is None:
            qa_results = MOCK_QA_RESULTS.copy()
        else:
            # Generate mock answers for custom questions
            qa_results = []
            for question in questions:
                answer = self._generate_mock_answer(question)
                qa_results.append({
                    "question": question,
                    "answer": answer,
                    "confidence": random.uniform(0.85, 0.96)
                })
        
        # Generate mock entities
        entities = []
        for entity_template in MOCK_ENTITIES:
            entities.append({
                "entity_type": entity_template["type"],
                "text": entity_template["text"],
                "confidence": entity_template["confidence"] + random.uniform(-0.05, 0.05),
                "bbox": None  # VQA doesn't typically provide bounding boxes
            })
        
        # Add some image-specific mock entities
        width, height = image.size
        entities.append({
            "entity_type": "IMAGE_SIZE",
            "text": f"{width}x{height}",
            "confidence": 1.0,
            "bbox": None
        })
        
        # Generate mock caption
        captions = [
            "A scanned document containing text and structured information",
            "Business document with multiple sections and headings",
            "Official document with stamps and signatures",
            "Form or invoice with tabular data",
            "Letter or correspondence with header and body text"
        ]
        
        return {
            "qa_results": qa_results,
            "entities": entities,
            "caption": random.choice(captions),
            "model": "mock_florence2",
            "additional_info": {
                "document_quality": random.choice(["high", "medium"]),
                "readability": random.uniform(0.8, 0.95)
            }
        }
    
    def _generate_mock_answer(self, question: str) -> str:
        """
        Generate a mock answer based on question keywords.
        
        Args:
            question: The question text
            
        Returns:
            Mock answer string
        """
        question_lower = question.lower()
        
        # Keyword-based answer generation
        if "type" in question_lower and "document" in question_lower:
            return random.choice(["Invoice", "Receipt", "Contract", "Form", "Letter"])
        
        elif "date" in question_lower:
            return "January 15, 2024"
        
        elif "amount" in question_lower or "money" in question_lower:
            return f"${random.randint(100, 9999)}.{random.randint(10, 99)}"
        
        elif "number" in question_lower or "id" in question_lower:
            return f"DOC-{random.randint(1000, 9999)}"
        
        elif "who" in question_lower or "name" in question_lower:
            return random.choice([
                "John Doe",
                "Acme Corporation",
                "Jane Smith",
                "Tech Solutions Inc."
            ])
        
        elif "when" in question_lower:
            return random.choice([
                "February 2024",
                "Q1 2024",
                "Last month",
                "This year"
            ])
        
        elif "where" in question_lower:
            return random.choice([
                "New York, NY",
                "San Francisco, CA",
                "Online",
                "Main Office"
            ])
        
        else:
            # Generic answer
            return "Information extracted from document analysis"
    
    def _parse_florence_output(self, output: str) -> str:
        """
        Parse Florence-2 model output.
        
        Florence-2 sometimes returns structured output that needs parsing.
        
        Args:
            output: Raw model output
            
        Returns:
            Cleaned answer string
        """
        # Remove special tokens and clean up
        cleaned = output.strip()
        
        # Florence-2 might return XML-like tags
        if "<" in cleaned and ">" in cleaned:
            # Extract content between tags
            import re
            match = re.search(r'>(.*?)<', cleaned)
            if match:
                cleaned = match.group(1).strip()
        
        return cleaned
    
    def _extract_entities_from_answer(
        self,
        question: str,
        answer: str
    ) -> List[Dict[str, Any]]:
        """
        Extract entities from QA results.
        
        Args:
            question: The question
            answer: The answer
            
        Returns:
            List of entity dictionaries
        """
        entities = []
        
        # Simple entity extraction based on question type
        question_lower = question.lower()
        
        if "date" in question_lower:
            entities.append({
                "entity_type": "DATE",
                "text": answer,
                "confidence": 0.88,
                "bbox": None
            })
        
        elif "amount" in question_lower or "money" in question_lower:
            entities.append({
                "entity_type": "MONEY",
                "text": answer,
                "confidence": 0.91,
                "bbox": None
            })
        
        elif "name" in question_lower or "who" in question_lower:
            if "corp" in answer.lower() or "inc" in answer.lower():
                entity_type = "ORGANIZATION"
            else:
                entity_type = "PERSON"
            
            entities.append({
                "entity_type": entity_type,
                "text": answer,
                "confidence": 0.89,
                "bbox": None
            })
        
        return entities
    
    def ask_custom_questions(
        self,
        image: Image.Image,
        questions: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Ask custom questions about an image.
        
        Args:
            image: Input PIL Image
            questions: List of questions to ask
            
        Returns:
            List of QA result dictionaries
        """
        result = self.process(image, questions=questions)
        return result.get("qa_results", [])
