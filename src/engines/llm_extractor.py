"""
LLM Extractor Module
====================

DeepSeek-powered intelligent field extractor with two-step workflow:
1. Clean and structure raw OCR text
2. Extract user-defined columns with confidence scores
"""

from typing import Dict, Any, List, Optional
import json
import os
from openai import OpenAI

from src.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL


class LLMExtractor:
    """
    DeepSeek-powered document field extractor.
    
    Two-step workflow:
    1. clean_text(): Clean and structure messy OCR output
    2. extract_fields(): Extract user-defined columns with confidence scores
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize LLM Extractor.
        
        Args:
            api_key: DeepSeek API key (defaults to config)
        """
        self.api_key = api_key or DEEPSEEK_API_KEY
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=DEEPSEEK_BASE_URL
        )
        self.model = DEEPSEEK_MODEL
    
    def clean_text(self, raw_text: str) -> str:
        """
        Step 1: Clean and structure raw OCR text.
        
        Args:
            raw_text: Raw OCR output (may contain errors, noise, formatting issues)
        
        Returns:
            Cleaned and structured text
        """
        prompt = f"""You are a document text cleaning assistant. The following is raw OCR output that may contain errors, formatting issues, or noise:

{raw_text}

Please clean and structure this text:
1. Fix OCR errors (e.g., "0" vs "O", "1" vs "l")
2. Organize into logical sections
3. Remove noise/artifacts
4. Preserve all important information
5. Fix spacing and formatting

Return only the cleaned text, no explanation."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful document processing assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # Low temperature for consistency
                stream=False
            )
            
            cleaned_text = response.choices[0].message.content.strip()
            return cleaned_text
            
        except Exception as e:
            print(f"❌ Error in LLM text cleaning: {e}")
            # Fallback: return original text
            return raw_text
    
    def extract_fields(
        self,
        cleaned_text: str,
        columns: List[str],
        context: Optional[str] = None
    ) -> Dict[str, Dict[str, Any]]:
        """
        Step 2: Extract user-defined columns with confidence scores.
        
        Args:
            cleaned_text: Cleaned text from step 1
            columns: List of column names to extract
            context: Optional context/hints for extraction
        
        Returns:
            Dictionary mapping column names to {value, confidence}
            Example:
            {
                "NIK": {"value": "3174012345678901", "confidence": 0.98},
                "Nama": {"value": "BUDI SANTOSO", "confidence": 0.95},
                "Email": {"value": null, "confidence": 0.0}
            }
        """
        # Build column list for prompt
        column_list = "\n".join([f"- {col}" for col in columns])
        
        context_hint = f"\nContext: {context}" if context else ""
        
        prompt = f"""You are a document extraction assistant. Given the following cleaned text:

{cleaned_text}
{context_hint}

Extract these columns and return as JSON with confidence scores (0.0-1.0):
{column_list}

Format:
{{
  "column_name": {{
    "value": "extracted value or null",
    "confidence": 0.95
  }}
}}

Rules:
1. If a field is not found or unclear, return: {{"value": null, "confidence": 0.0}}
2. Confidence should reflect how certain you are about the extraction
3. Preserve original formatting (e.g., dates, numbers)
4. Return ONLY valid JSON, no explanation or markdown code blocks

JSON:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a precise document extraction assistant. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                stream=False
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Clean up response (remove markdown code blocks if present)
            if result_text.startswith("```"):
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
                result_text = result_text.strip()
            
            # Parse JSON
            extracted_data = json.loads(result_text)
            
            # Validate structure
            validated_data = {}
            for col in columns:
                if col in extracted_data:
                    field_data = extracted_data[col]
                    # Ensure correct structure
                    if isinstance(field_data, dict) and 'value' in field_data and 'confidence' in field_data:
                        validated_data[col] = field_data
                    else:
                        # Fix malformed response
                        validated_data[col] = {
                            "value": field_data if field_data else None,
                            "confidence": 0.5
                        }
                else:
                    # Column not found in response
                    validated_data[col] = {
                        "value": None,
                        "confidence": 0.0
                    }
            
            return validated_data
            
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing LLM JSON response: {e}")
            print(f"Raw response: {result_text}")
            # Return null for all fields
            return {col: {"value": None, "confidence": 0.0} for col in columns}
            
        except Exception as e:
            print(f"❌ Error in LLM field extraction: {e}")
            # Return null for all fields
            return {col: {"value": None, "confidence": 0.0} for col in columns}
    
    def process(
        self,
        raw_text: str,
        columns: List[str],
        skip_cleaning: bool = False,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Full two-step processing pipeline.
        
        Args:
            raw_text: Raw OCR text
            columns: Columns to extract
            skip_cleaning: If True, skip step 1 (use if text is already clean)
            context: Optional context for extraction
        
        Returns:
            Dictionary with cleaned_text and extracted_fields
        """
        # Step 1: Clean text
        if skip_cleaning:
            cleaned_text = raw_text
        else:
            print("🧹 Cleaning text with AI...")
            cleaned_text = self.clean_text(raw_text)
        
        # Step 2: Extract fields
        print(f"📊 Extracting {len(columns)} fields...")
        extracted_fields = self.extract_fields(cleaned_text, columns, context)
        
        return {
            "cleaned_text": cleaned_text,
            "extracted_fields": extracted_fields,
            "total_fields": len(columns),
            "found_fields": sum(1 for f in extracted_fields.values() if f['value'] is not None)
        }
