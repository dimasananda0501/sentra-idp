# Sentra-IDP Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Installation

```bash
# Clone or extract the project
cd sentra-idp

# Option A: Windows (Automatic Setup)
SETUP.bat

# Option B: Manual Setup (Linux/Mac/Windows)
pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
# Launch Streamlit app
streamlit run app/main.py
```

The application will open in your browser at `http://localhost:8501`

### Step 3: Process Your First Document

1. **Upload a file** (JPG, PNG, PDF, or MP4)
2. **Click "Process Document"**
3. **View the results** in different tabs

## 📋 Usage Examples

### Example 1: Process an Invoice (Mock Mode)

```bash
# The app starts in mock mode by default
# Simply upload any invoice image and click process
# Results will be generated instantly for testing
```

### Example 2: Process a Video

```bash
# Upload an MP4 file
# The system will automatically extract the sharpest frame
# Then process it for text extraction
```

### Example 3: Custom Questions

```bash
# Enable "Ask Custom Questions" in the sidebar
# Add questions like:
#   - What is the invoice number?
#   - What is the total amount?
#   - Who is the customer?
# Process the document
# See answers in the "Q&A Results" tab
```

## 🔧 Switching to Production Mode

To use real AI models instead of mock data:

### Option 1: Via UI
- Uncheck "Use Mock Mode" in the sidebar
- Process your document

### Option 2: Via Environment Variable
```bash
export USE_MOCK_MODELS=false
streamlit run app/main.py
```

### Option 3: Edit config.py
```python
# In src/config.py, change:
USE_MOCK_MODELS = False
```

**Note:** Production mode requires downloading ~2GB of model weights and more RAM.

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test
python tests/test_ingestion.py
```

## 🐳 Docker Deployment (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    poppler-utils \
    ffmpeg \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

# Copy files
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Expose port
EXPOSE 8501

# Run app
CMD ["streamlit", "run", "app/main.py"]
```

Build and run:
```bash
docker build -t sentra-idp .
docker run -p 8501:8501 sentra-idp
```

## ☁️ Deploy to Hugging Face Spaces

1. Create a new Space on [huggingface.co/spaces](https://huggingface.co/spaces)
2. Select "Streamlit" as the SDK
3. Upload all project files
4. The app will deploy automatically!

Files needed:
- ✅ `app/` directory
- ✅ `src/` directory
- ✅ `requirements.txt`
- ✅ `packages.txt` (for system dependencies)

## 💡 Tips & Tricks

### Optimize for Speed
- Keep mock mode enabled for rapid testing
- Use smaller images (<1000px) for faster processing
- Enable caching in production

### Improve Accuracy
- Use high-quality scans (300 DPI for PDFs)
- Ensure good lighting for photos
- Crop images to focus on the document

### Batch Processing
```python
from pathlib import Path
from src.engines import LayoutEngine, VQAEngine
from src.ingestion import load_image

# Initialize engines
layout = LayoutEngine(mock_mode=False)
vqa = VQAEngine(mock_mode=False)

# Process multiple files
for file_path in Path("documents/").glob("*.jpg"):
    image = load_image(file_path)
    result = layout.process(image)
    print(f"Processed: {file_path.name}")
```

## 🆘 Troubleshooting

### PDF Loading Issues
```bash
# Ubuntu/Debian
sudo apt-get install poppler-utils

# macOS
brew install poppler
```

### Video Processing Issues
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

### Memory Issues
- Reduce image sizes
- Enable model quantization
- Use mock mode for testing
- Close other applications

### Import Errors
```bash
# Ensure you're in the project directory
cd sentra-idp

# Run from correct location
python -m streamlit run app/main.py
```

## 📚 Next Steps

- Read the full [README.md](README.md)
- Explore the [source code](src/)
- Check out the [examples](examples/) (if available)
- Contribute on GitHub!

---

**Need help?** Open an issue on GitHub or check the documentation.
