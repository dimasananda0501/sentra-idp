"""
Global Configuration for Sentra-IDP
====================================

This module contains all global settings and configuration parameters
for the Sentra-IDP system.
"""

import os
from pathlib import Path

# ============================================================================
# PROJECT PATHS
# ============================================================================
PROJECT_ROOT = Path(__file__).parent.parent
SRC_DIR = PROJECT_ROOT / "src"
APP_DIR = PROJECT_ROOT / "app"

# Tesseract OCR Path
# Auto-detect Tesseract based on OS
import shutil
import platform

if platform.system() == "Windows":
    # Windows: Check local installation first
    TESSERACT_PATH = PROJECT_ROOT / "Tesseract-OCR" / "tesseract.exe"
    if not TESSERACT_PATH.exists():
        # Try system PATH
        tesseract_cmd = shutil.which("tesseract")
        if tesseract_cmd:
            TESSERACT_PATH = Path(tesseract_cmd)
else:
    # Linux/Mac: Use system installation (for Streamlit Cloud)
    tesseract_cmd = shutil.which("tesseract")
    if tesseract_cmd:
        TESSERACT_PATH = Path(tesseract_cmd)
    else:
        # Fallback to common Linux path
        TESSERACT_PATH = Path("/usr/bin/tesseract")

# Poppler Path (for PDF support)
# On Linux (Streamlit Cloud), poppler-utils is installed via packages.txt and available in PATH
# On Windows, we check for local installation
if platform.system() == "Windows":
    POPPLER_PATH = PROJECT_ROOT / "poppler" / "poppler-24.08.0" / "Library" / "bin"
    if POPPLER_PATH.exists():
        # Add to PATH for pdf2image on Windows
        os.environ["PATH"] = str(POPPLER_PATH) + os.pathsep + os.environ.get("PATH", "")
else:
    # Linux/Mac: poppler-utils installed via apt (packages.txt)
    # Already in system PATH, no configuration needed
    POPPLER_PATH = None

# ============================================================================
# MODEL CONFIGURATION
# ============================================================================

# Set to False to use real AI models (requires downloading ~2GB of weights)
# Set to True for instant testing with mock data
USE_MOCK_MODELS = False  # Production mode only

# Model identifiers from Hugging Face Hub
LAYOUT_MODEL_ID = "microsoft/layoutlmv3-base"
VQA_MODEL_ID = "microsoft/Florence-2-base"

# Device configuration
DEVICE = "cpu"  # For free-tier deployment

# Model optimization settings
USE_4BIT_QUANTIZATION = False  # Enable for memory efficiency (requires bitsandbytes)
USE_8BIT_QUANTIZATION = False  # Alternative to 4-bit

# ============================================================================
# DEEPSEEK API CONFIGURATION
# ============================================================================

# DeepSeek API for LLM-powered extraction
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")  # User must provide
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"

# Extraction modes
EXTRACTION_MODE_STATIC = "static"
EXTRACTION_MODE_FLEXIBLE = "flexible"

# ============================================================================
# VIDEO PROCESSING CONFIGURATION
# ============================================================================

# Frame sampling interval (seconds)
VIDEO_SAMPLE_INTERVAL = 0.5

# Minimum blur score threshold (lower = more blurry)
MIN_BLUR_THRESHOLD = 100.0

# Maximum number of frames to process (prevents OOM on long videos)
MAX_FRAMES_TO_PROCESS = 200

# ============================================================================
# MEDIA PROCESSING CONFIGURATION
# ============================================================================

# Supported file extensions
SUPPORTED_IMAGE_FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"}
SUPPORTED_VIDEO_FORMATS = {".mp4", ".avi", ".mov", ".mkv"}
SUPPORTED_DOCUMENT_FORMATS = {".pdf"}

# Image processing
MAX_IMAGE_SIZE = (2048, 2048)  # Resize larger images to this size
IMAGE_QUALITY = 95  # JPEG quality for saved images

# PDF processing
PDF_DPI = 200  # DPI for PDF to image conversion

# ============================================================================
# UI CONFIGURATION
# ============================================================================

# Streamlit page configuration
PAGE_TITLE = "Sentra-IDP: Intelligent Document Processing"
PAGE_ICON = "📄"
LAYOUT = "wide"

# Theme colors (for visualization)
BBOX_COLOR = (0, 255, 0)  # Green bounding boxes
BBOX_THICKNESS = 2
TEXT_COLOR = (255, 0, 0)  # Red text labels
TEXT_FONT_SCALE = 0.5

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ============================================================================
# PERFORMANCE CONFIGURATION
# ============================================================================

# Timeout for processing (seconds)
PROCESSING_TIMEOUT = 300

# Cache settings
ENABLE_CACHING = True
CACHE_TTL = 3600  # Cache time-to-live in seconds

# ============================================================================
# MOCK DATA CONFIGURATION (for testing)
# ============================================================================

MOCK_CONFIDENCE_SCORE = 0.85
MOCK_ENTITIES = [
    {"type": "PERSON", "text": "John Doe", "confidence": 0.92},
    {"type": "DATE", "text": "2024-01-15", "confidence": 0.88},
    {"type": "ORGANIZATION", "text": "Acme Corp", "confidence": 0.95},
]

MOCK_TEXT_BLOCKS = [
    {"text": "Invoice Number: INV-2024-001", "bbox": [100, 50, 300, 80]},
    {"text": "Total Amount: $1,234.56", "bbox": [100, 200, 300, 230]},
    {"text": "Due Date: February 15, 2024", "bbox": [100, 250, 350, 280]},
]

MOCK_QA_RESULTS = [
    {"question": "What is the document type?", "answer": "Invoice", "confidence": 0.94},
    {"question": "What is the total amount?", "answer": "$1,234.56", "confidence": 0.91},
]

# ============================================================================
# VALIDATION SETTINGS
# ============================================================================

# Minimum confidence threshold for accepting results
MIN_CONFIDENCE_THRESHOLD = 0.5

# Maximum file size (MB)
MAX_FILE_SIZE_MB = 50

# ============================================================================
# API CONFIGURATION (for future extensions)
# ============================================================================

API_VERSION = "v1"
API_RATE_LIMIT = 100  # requests per hour

# ============================================================================
# FEATURE FLAGS
# ============================================================================

ENABLE_BATCH_PROCESSING = False
ENABLE_ASYNC_PROCESSING = False
ENABLE_RESULT_EXPORT = True
ENABLE_VISUALIZATION = True

# ============================================================================
# ENVIRONMENT-SPECIFIC OVERRIDES
# ============================================================================

# Check if running in Hugging Face Spaces
IS_HF_SPACES = os.getenv("SPACE_ID") is not None

if IS_HF_SPACES:
    # Adjust settings for HF Spaces environment
    USE_MOCK_MODELS = os.getenv("USE_MOCK_MODELS", "true").lower() == "true"
    MAX_FILE_SIZE_MB = 25  # Lower limit for free tier
    PROCESSING_TIMEOUT = 180  # Shorter timeout
