"""
Unit Tests for Ingestion Module
================================

Tests for media loading and video processing.
"""

import unittest
from pathlib import Path
import numpy as np
from PIL import Image
import tempfile
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingestion.media_loader import (
    load_image,
    validate_image_format,
    resize_image_if_needed,
    convert_to_rgb,
    image_to_numpy,
    numpy_to_image,
    get_image_info,
)


class TestMediaLoader(unittest.TestCase):
    """Test cases for media_loader module."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a test image
        self.test_image = Image.new('RGB', (800, 600), color='red')
        
        # Create temporary file
        self.temp_file = tempfile.NamedTemporaryFile(
            suffix='.jpg',
            delete=False
        )
        self.test_image.save(self.temp_file.name)
        self.temp_path = Path(self.temp_file.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if self.temp_path.exists():
            self.temp_path.unlink()
    
    def test_load_image_from_path(self):
        """Test loading image from file path."""
        loaded_image = load_image(self.temp_path)
        
        self.assertIsInstance(loaded_image, Image.Image)
        self.assertEqual(loaded_image.mode, 'RGB')
        self.assertEqual(loaded_image.size, (800, 600))
    
    def test_validate_image_format(self):
        """Test image format validation."""
        # Valid formats
        self.assertTrue(validate_image_format('test.jpg'))
        self.assertTrue(validate_image_format('test.png'))
        
        # Invalid format should raise error
        with self.assertRaises(Exception):
            validate_image_format('test.txt')
    
    def test_resize_image_if_needed(self):
        """Test image resizing."""
        # Create large image
        large_image = Image.new('RGB', (3000, 2000))
        
        # Resize
        resized = resize_image_if_needed(large_image, max_size=(2048, 2048))
        
        # Check dimensions
        self.assertLessEqual(resized.width, 2048)
        self.assertLessEqual(resized.height, 2048)
        
        # Aspect ratio should be preserved
        original_ratio = large_image.width / large_image.height
        resized_ratio = resized.width / resized.height
        self.assertAlmostEqual(original_ratio, resized_ratio, places=2)
    
    def test_convert_to_rgb(self):
        """Test RGB conversion."""
        # RGBA image
        rgba_image = Image.new('RGBA', (100, 100), color=(255, 0, 0, 128))
        rgb_image = convert_to_rgb(rgba_image)
        
        self.assertEqual(rgb_image.mode, 'RGB')
        
        # Grayscale image
        gray_image = Image.new('L', (100, 100), color=128)
        rgb_from_gray = convert_to_rgb(gray_image)
        
        self.assertEqual(rgb_from_gray.mode, 'RGB')
    
    def test_image_to_numpy(self):
        """Test PIL to NumPy conversion."""
        numpy_array = image_to_numpy(self.test_image)
        
        self.assertIsInstance(numpy_array, np.ndarray)
        self.assertEqual(numpy_array.shape, (600, 800, 3))
        self.assertEqual(numpy_array.dtype, np.uint8)
    
    def test_numpy_to_image(self):
        """Test NumPy to PIL conversion."""
        # Create numpy array
        array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        
        # Convert to image
        image = numpy_to_image(array)
        
        self.assertIsInstance(image, Image.Image)
        self.assertEqual(image.size, (100, 100))
    
    def test_get_image_info(self):
        """Test image info extraction."""
        info = get_image_info(self.test_image)
        
        self.assertEqual(info['mode'], 'RGB')
        self.assertEqual(info['width'], 800)
        self.assertEqual(info['height'], 600)
        self.assertEqual(info['size'], (800, 600))


class TestVideoProcessing(unittest.TestCase):
    """Test cases for video processing."""
    
    def test_laplacian_variance_calculation(self):
        """Test blur score calculation."""
        from src.ingestion.video_proc import calculate_laplacian_variance
        
        # Create sharp image (high frequency content)
        sharp = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        sharp_score = calculate_laplacian_variance(sharp)
        
        # Create blurry image (low frequency content)
        blurry = np.ones((100, 100), dtype=np.uint8) * 128
        blurry_score = calculate_laplacian_variance(blurry)
        
        # Sharp image should have higher score
        self.assertGreater(sharp_score, blurry_score)
        self.assertGreater(sharp_score, 0)


class TestSchemas(unittest.TestCase):
    """Test cases for Pydantic schemas."""
    
    def test_extraction_result_creation(self):
        """Test ExtractionResult model."""
        from src.schemas.output import create_extraction_result
        
        result = create_extraction_result(
            filename="test.pdf",
            entities=[
                {"entity_type": "PERSON", "text": "John Doe", "confidence": 0.95}
            ],
            confidence_score=0.9,
            processing_time=1.5
        )
        
        self.assertEqual(result.filename, "test.pdf")
        self.assertEqual(result.confidence_score, 0.9)
        self.assertEqual(result.processing_time, 1.5)
        
        # Test entity extraction
        entities = result.get_entities()
        self.assertEqual(len(entities), 1)
        self.assertEqual(entities[0].text, "John Doe")
    
    def test_bounding_box_validation(self):
        """Test BoundingBox model validation."""
        from src.schemas.output import BoundingBox
        
        # Valid bbox
        bbox = BoundingBox(x_min=10, y_min=20, x_max=100, y_max=200)
        
        self.assertEqual(bbox.width, 90)
        self.assertEqual(bbox.height, 180)
        self.assertEqual(bbox.area, 16200)
        self.assertEqual(bbox.center, (55, 110))
        
        # Invalid bbox (negative coordinates)
        with self.assertRaises(Exception):
            BoundingBox(x_min=-10, y_min=20, x_max=100, y_max=200)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
