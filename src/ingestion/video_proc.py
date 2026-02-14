"""
Video Processing Module
========================

Extracts the sharpest (least blurry) frame from a video file
using Laplacian Variance (blur detection).

Algorithm:
1. Sample frames at regular intervals
2. Calculate Laplacian variance for each frame (blur score)
3. Return the frame with the highest score (sharpest)
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Union, Optional, Tuple, List
from PIL import Image

from src.config import (
    VIDEO_SAMPLE_INTERVAL,
    MIN_BLUR_THRESHOLD,
    MAX_FRAMES_TO_PROCESS,
)


class VideoProcessingError(Exception):
    """Custom exception for video processing errors."""
    pass


def calculate_laplacian_variance(frame: np.ndarray) -> float:
    """
    Calculate the Laplacian variance of an image (blur score).
    
    Higher values indicate sharper images (less blur).
    Lower values indicate blurrier images.
    
    Args:
        frame: Image frame as NumPy array (BGR or grayscale)
        
    Returns:
        Laplacian variance score (higher = sharper)
    """
    # Convert to grayscale if needed
    if len(frame.shape) == 3:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    else:
        gray = frame
    
    # Calculate Laplacian
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    
    # Calculate variance
    variance = laplacian.var()
    
    return variance


def sample_video_frames(
    video_path: Union[str, Path],
    sample_interval: float = VIDEO_SAMPLE_INTERVAL,
    max_frames: int = MAX_FRAMES_TO_PROCESS
) -> List[Tuple[int, np.ndarray, float]]:
    """
    Sample frames from a video at regular intervals with blur scores.
    
    Args:
        video_path: Path to video file
        sample_interval: Interval between samples in seconds
        max_frames: Maximum number of frames to process
        
    Returns:
        List of tuples: (frame_number, frame_array, blur_score)
        
    Raises:
        VideoProcessingError: If video cannot be read
    """
    video_path = Path(video_path)
    
    if not video_path.exists():
        raise VideoProcessingError(f"Video file not found: {video_path}")
    
    # Open video capture
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        raise VideoProcessingError(f"Failed to open video: {video_path}")
    
    try:
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        print(f"Video Info: {total_frames} frames, {fps:.2f} FPS, {duration:.2f}s duration")
        
        # Calculate frame interval
        frame_interval = int(fps * sample_interval)
        
        if frame_interval < 1:
            frame_interval = 1
        
        sampled_frames = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Sample frame at intervals
            if frame_count % frame_interval == 0:
                # Calculate blur score
                blur_score = calculate_laplacian_variance(frame)
                
                sampled_frames.append((frame_count, frame.copy(), blur_score))
                
                print(f"Frame {frame_count}: Blur score = {blur_score:.2f}")
                
                # Stop if max frames reached
                if len(sampled_frames) >= max_frames:
                    print(f"Reached maximum of {max_frames} frames")
                    break
            
            frame_count += 1
        
        print(f"Sampled {len(sampled_frames)} frames from video")
        
        return sampled_frames
    
    finally:
        cap.release()


def get_best_frame(
    video_path: Union[str, Path],
    sample_interval: float = VIDEO_SAMPLE_INTERVAL,
    min_blur_threshold: float = MIN_BLUR_THRESHOLD,
    return_metadata: bool = False
) -> Union[Image.Image, Tuple[Image.Image, dict]]:
    """
    Extract the sharpest frame from a video file.
    
    This is the main function for video processing in Sentra-IDP.
    
    Args:
        video_path: Path to video file
        sample_interval: Interval between samples in seconds
        min_blur_threshold: Minimum acceptable blur score
        return_metadata: If True, return metadata along with image
        
    Returns:
        PIL Image of the sharpest frame
        OR
        Tuple of (PIL Image, metadata dict) if return_metadata=True
        
    Raises:
        VideoProcessingError: If no suitable frame found
    """
    print(f"\n{'='*60}")
    print(f"Processing video: {Path(video_path).name}")
    print(f"{'='*60}")
    
    # Sample frames with blur scores
    sampled_frames = sample_video_frames(
        video_path,
        sample_interval=sample_interval
    )
    
    if not sampled_frames:
        raise VideoProcessingError("No frames could be extracted from video")
    
    # Find frame with highest blur score (sharpest)
    best_frame_idx = np.argmax([score for _, _, score in sampled_frames])
    frame_number, best_frame, best_score = sampled_frames[best_frame_idx]
    
    print(f"\n{'='*60}")
    print(f"Best frame selected: Frame #{frame_number}")
    print(f"Blur score: {best_score:.2f}")
    print(f"{'='*60}\n")
    
    # Check if frame meets quality threshold
    if best_score < min_blur_threshold:
        print(f"Warning: Best frame blur score ({best_score:.2f}) is below "
              f"threshold ({min_blur_threshold}). Image may be blurry.")
    
    # Convert BGR to RGB
    best_frame_rgb = cv2.cvtColor(best_frame, cv2.COLOR_BGR2RGB)
    
    # Convert to PIL Image
    pil_image = Image.fromarray(best_frame_rgb)
    
    if return_metadata:
        metadata = {
            "frame_number": frame_number,
            "blur_score": best_score,
            "total_frames_sampled": len(sampled_frames),
            "sample_interval": sample_interval,
            "image_size": pil_image.size,
        }
        return pil_image, metadata
    
    return pil_image


def analyze_video_quality(
    video_path: Union[str, Path],
    sample_interval: float = VIDEO_SAMPLE_INTERVAL
) -> dict:
    """
    Analyze the overall quality of a video by examining blur scores.
    
    Args:
        video_path: Path to video file
        sample_interval: Interval between samples in seconds
        
    Returns:
        Dictionary with quality statistics
    """
    sampled_frames = sample_video_frames(video_path, sample_interval)
    
    if not sampled_frames:
        return {"error": "No frames extracted"}
    
    blur_scores = [score for _, _, score in sampled_frames]
    
    return {
        "total_frames_sampled": len(sampled_frames),
        "min_blur_score": min(blur_scores),
        "max_blur_score": max(blur_scores),
        "mean_blur_score": np.mean(blur_scores),
        "median_blur_score": np.median(blur_scores),
        "std_blur_score": np.std(blur_scores),
        "recommended_frame": np.argmax(blur_scores),
    }


def extract_frame_at_timestamp(
    video_path: Union[str, Path],
    timestamp: float
) -> Optional[Image.Image]:
    """
    Extract a specific frame at a given timestamp.
    
    Args:
        video_path: Path to video file
        timestamp: Timestamp in seconds
        
    Returns:
        PIL Image at the specified timestamp, or None if failed
    """
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        return None
    
    try:
        # Get FPS
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Calculate frame number
        frame_number = int(timestamp * fps)
        
        # Set position
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        
        # Read frame
        ret, frame = cap.read()
        
        if not ret:
            return None
        
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        return Image.fromarray(frame_rgb)
    
    finally:
        cap.release()


def save_best_frame(
    video_path: Union[str, Path],
    output_path: Union[str, Path],
    **kwargs
) -> None:
    """
    Extract and save the best frame from a video.
    
    Args:
        video_path: Path to video file
        output_path: Path to save the extracted frame
        **kwargs: Additional arguments for get_best_frame()
    """
    best_frame = get_best_frame(video_path, **kwargs)
    best_frame.save(output_path)
    print(f"Best frame saved to {output_path}")


# ============================================================================
# Utility Functions
# ============================================================================

def is_video_file(file_path: Union[str, Path]) -> bool:
    """
    Check if a file is a valid video file.
    
    Args:
        file_path: Path to check
        
    Returns:
        True if file can be opened as video
    """
    cap = cv2.VideoCapture(str(file_path))
    is_valid = cap.isOpened()
    cap.release()
    return is_valid


def get_video_info(video_path: Union[str, Path]) -> dict:
    """
    Get metadata information about a video.
    
    Args:
        video_path: Path to video file
        
    Returns:
        Dictionary with video metadata
    """
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        return {"error": "Failed to open video"}
    
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = frame_count / fps if fps > 0 else 0
        
        return {
            "fps": fps,
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "duration_seconds": duration,
            "resolution": f"{width}x{height}",
        }
    finally:
        cap.release()
