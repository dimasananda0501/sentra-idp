"""
Media Loader Module
===================

Handles loading of images and PDF documents.
Includes preprocessing and validation.
"""

import io
from pathlib import Path
from typing import Union, List
from PIL import Image
import numpy as np

try:
    from pdf2image import convert_from_path, convert_from_bytes
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
    print("Warning: pdf2image not available. PDF support disabled.")

from src.config import (
    MAX_IMAGE_SIZE,
    IMAGE_QUALITY,
    PDF_DPI,
    SUPPORTED_IMAGE_FORMATS,
)


class MediaLoadError(Exception):
    """Custom exception for media loading errors."""
    pass


def validate_image_format(file_path: Union[str, Path]) -> bool:
    """
    Validate if file has a supported image extension.
    
    Args:
        file_path: Path to the image file
        
    Returns:
        True if format is supported
        
    Raises:
        MediaLoadError: If format is not supported
    """
    path = Path(file_path)
    extension = path.suffix.lower()
    
    if extension not in SUPPORTED_IMAGE_FORMATS:
        raise MediaLoadError(
            f"Unsupported image format: {extension}. "
            f"Supported formats: {', '.join(SUPPORTED_IMAGE_FORMATS)}"
        )
    
    return True


def resize_image_if_needed(
    image: Image.Image,
    max_size: tuple = MAX_IMAGE_SIZE
) -> Image.Image:
    """
    Resize image if it exceeds maximum dimensions while maintaining aspect ratio.
    
    Args:
        image: PIL Image object
        max_size: Maximum (width, height) tuple
        
    Returns:
        Resized image or original if no resize needed
    """
    if image.size[0] <= max_size[0] and image.size[1] <= max_size[1]:
        return image
    
    # Calculate scaling factor
    width_ratio = max_size[0] / image.size[0]
    height_ratio = max_size[1] / image.size[1]
    scale_factor = min(width_ratio, height_ratio)
    
    new_width = int(image.size[0] * scale_factor)
    new_height = int(image.size[1] * scale_factor)
    
    resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    print(f"Image resized from {image.size} to {resized.size}")
    
    return resized


def convert_to_rgb(image: Image.Image) -> Image.Image:
    """
    Convert image to RGB mode if necessary.
    
    Args:
        image: PIL Image object
        
    Returns:
        RGB image
    """
    if image.mode == 'RGB':
        return image
    
    if image.mode == 'RGBA':
        # Create white background
        background = Image.new('RGB', image.size, (255, 255, 255))
        background.paste(image, mask=image.split()[3])  # Use alpha channel as mask
        return background
    
    return image.convert('RGB')


def load_image(
    file_path: Union[str, Path, bytes, io.BytesIO],
    resize: bool = True,
    to_rgb: bool = True
) -> Image.Image:
    """
    Load an image file with validation and preprocessing.
    
    Args:
        file_path: Path to image file, bytes, or BytesIO object
        resize: Whether to resize if image exceeds max dimensions
        to_rgb: Whether to convert to RGB mode
        
    Returns:
        Loaded and preprocessed PIL Image
        
    Raises:
        MediaLoadError: If image cannot be loaded
    """
    try:
        # Handle different input types
        if isinstance(file_path, (str, Path)):
            validate_image_format(file_path)
            image = Image.open(file_path)
        elif isinstance(file_path, bytes):
            image = Image.open(io.BytesIO(file_path))
        elif isinstance(file_path, io.BytesIO):
            image = Image.open(file_path)
        else:
            raise MediaLoadError(f"Unsupported input type: {type(file_path)}")
        
        # Preprocessing
        if to_rgb:
            image = convert_to_rgb(image)
        
        if resize:
            image = resize_image_if_needed(image)
        
        return image
    
    except Exception as e:
        raise MediaLoadError(f"Failed to load image: {str(e)}") from e


def load_pdf(
    file_path: Union[str, Path, bytes],
    dpi: int = PDF_DPI,
    first_page_only: bool = True
) -> Union[Image.Image, List[Image.Image]]:
    """
    Convert PDF to image(s).
    
    Args:
        file_path: Path to PDF file or PDF bytes
        dpi: Resolution for PDF rendering
        first_page_only: If True, return only first page; else return all pages
        
    Returns:
        Single PIL Image (if first_page_only=True) or list of images
        
    Raises:
        MediaLoadError: If PDF cannot be loaded or converted
    """
    if not PDF_SUPPORT:
        raise MediaLoadError(
            "PDF support not available. Install pdf2image and poppler-utils."
        )
    
    try:
        # Convert PDF to images
        if isinstance(file_path, bytes):
            images = convert_from_bytes(
                file_path,
                dpi=dpi,
                fmt='png'
            )
        else:
            images = convert_from_path(
                file_path,
                dpi=dpi,
                fmt='png'
            )
        
        if not images:
            raise MediaLoadError("PDF conversion resulted in no pages")
        
        print(f"PDF converted to {len(images)} page(s) at {dpi} DPI")
        
        # Apply preprocessing to all images
        processed_images = [
            resize_image_if_needed(convert_to_rgb(img))
            for img in images
        ]
        
        if first_page_only:
            return processed_images[0]
        
        return processed_images
    
    except Exception as e:
        raise MediaLoadError(f"Failed to load PDF: {str(e)}") from e


def image_to_numpy(image: Image.Image) -> np.ndarray:
    """
    Convert PIL Image to NumPy array.
    
    Args:
        image: PIL Image object
        
    Returns:
        NumPy array (H, W, C)
    """
    return np.array(image)


def numpy_to_image(array: np.ndarray) -> Image.Image:
    """
    Convert NumPy array to PIL Image.
    
    Args:
        array: NumPy array (H, W, C)
        
    Returns:
        PIL Image object
    """
    if array.dtype != np.uint8:
        array = (array * 255).astype(np.uint8)
    
    return Image.fromarray(array)


def save_image(
    image: Image.Image,
    output_path: Union[str, Path],
    quality: int = IMAGE_QUALITY
) -> None:
    """
    Save image to file.
    
    Args:
        image: PIL Image object
        output_path: Path to save the image
        quality: JPEG quality (1-100)
    """
    path = Path(output_path)
    
    # Ensure directory exists
    path.parent.mkdir(parents=True, exist_ok=True)
    
    # Determine format from extension
    extension = path.suffix.lower()
    save_kwargs = {}
    
    if extension in {'.jpg', '.jpeg'}:
        save_kwargs['quality'] = quality
        save_kwargs['optimize'] = True
    
    image.save(path, **save_kwargs)
    print(f"Image saved to {path}")


# ============================================================================
# Utility Functions
# ============================================================================

def get_image_info(image: Image.Image) -> dict:
    """
    Get metadata information about an image.
    
    Args:
        image: PIL Image object
        
    Returns:
        Dictionary with image metadata
    """
    return {
        "mode": image.mode,
        "size": image.size,
        "width": image.width,
        "height": image.height,
        "format": image.format,
        "info": image.info,
    }


def is_valid_image(file_path: Union[str, Path]) -> bool:
    """
    Check if a file is a valid image without loading it fully.
    
    Args:
        file_path: Path to check
        
    Returns:
        True if file is a valid image
    """
    try:
        with Image.open(file_path) as img:
            img.verify()
        return True
    except Exception:
        return False
