# Sentra-IDP: Intelligent Document Processing

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red)
![Docker](https://img.shields.io/badge/Docker-Ready-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

## 🚀 Live Demo

**Try it now:** [https://sentra-idp.streamlit.app/](https://sentra-idp.streamlit.app/)

> 💡 **Quick Start**: Upload any document (KTP, invoice, receipt) and extract custom fields with AI in seconds!

## 🎯 Overview

**Sentra-IDP** is a production-ready Intelligent Document Processing system powered by AI. Extract custom fields from any document (KTP, invoices, receipts, etc.) using advanced OCR and Large Language Models.

### ✨ Key Features

- 🤖 **Dual-Mode Extraction**:
  - **Flexible Mode**: AI-powered extraction with custom fields (DeepSeek LLM)
  - **Static Mode**: Template-based extraction for KTP, SIM, etc. (Coming Soon)
- 📄 **Multi-Format Support**: Process JPG, PNG, PDF, and MP4 files
- 🎯 **Custom Field Extraction**: Define any columns you need
- 📊 **Confidence Scores**: Each field comes with 0-100% confidence rating
- 🐳 **Docker Ready**: Production-ready containerized deployment
- 🔒 **Secure**: User-provided API keys, no hardcoded secrets
- 🎨 **Interactive UI**: Clean Streamlit interface with real-time visualization

---

## 🏗️ Architecture

### Flexible Mode Workflow

```
Document Upload → OCR Extraction → AI Text Cleaning → Custom Field Extraction → JSON Output
                      ↓                    ↓                      ↓
                  Tesseract           DeepSeek AI          Confidence Scores
```

### Technology Stack

- **Frontend**: Streamlit
- **OCR Engine**: Tesseract (English + Indonesian)
- **LLM**: DeepSeek Chat API
- **PDF Processing**: Poppler
- **Containerization**: Docker + Docker Compose

---

## 📦 Installation

### Prerequisites

- Python 3.11+
- Docker (recommended for production)
- DeepSeek API Key ([Get one here](https://platform.deepseek.com))

### 🐳 Docker Deployment (Recommended)

```bash
# 1. Clone repository
git clone https://github.com/yourusername/sentra-idp.git
cd sentra-idp

# 2. Create environment file
cp .env.example .env

# 3. Edit .env and add your DeepSeek API key
nano .env
# Add: DEEPSEEK_API_KEY=sk-your-actual-key-here

# 4. Build and run with docker-compose
docker-compose up -d

# 5. Access the app
# Open browser: http://localhost:8501
```

### 💻 Local Development Setup

```bash
# 1. Clone repository
git clone https://github.com/yourusername/sentra-idp.git
cd sentra-idp

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Install system dependencies (Ubuntu/Debian)
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-ind poppler-utils

# 5. Run the application
streamlit run app/main.py
```

---

## � Usage

### Flexible Mode (AI-Powered Extraction)

1. **Enter API Key**: Input your DeepSeek API key in the sidebar
2. **Upload Document**: Upload KTP, invoice, receipt, or any document
3. **Extract Text**: Click "🔍 Extract Text" to run OCR
4. **Beautify Text**: Click "✨ Beautify Text" to clean with AI
5. **Define Fields**: Enter custom column names (e.g., NIK, Nama, Alamat)
6. **Extract Fields**: Click "📊 Extract Fields" to get structured data
7. **Download JSON**: Export results with confidence scores

### Example: KTP Extraction

**Input Columns**:
```
NIK
Nama Lengkap
Tempat/Tanggal Lahir
Alamat
RT/RW
Agama
Status Perkawinan
```

**Output**:
```json
{
  "NIK": {
    "value": "3174012345678901",
    "confidence": 0.99
  },
  "Nama Lengkap": {
    "value": "BUDI SANTOSO",
    "confidence": 0.98
  },
  "Alamat": {
    "value": "JL. SUDIRMAN NO. 123",
    "confidence": 0.95
  }
}
```

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:

```env
# Required: DeepSeek API Key
DEEPSEEK_API_KEY=sk-your-api-key-here

# Optional
LOG_LEVEL=INFO
DEVICE=cpu
```

### Docker Commands

```bash
# Build image
docker build -t sentra-idp:latest .

# Run with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after changes
docker-compose up -d --build
```

---

## 📁 Project Structure

```
sentra-idp/
│
├── README.md                # This file
├── requirements.txt         # Python dependencies
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose setup
├── .env.example             # Environment variables template
│
├── app/                     # Frontend Layer
│   ├── main.py              # Streamlit application
│   └── utils_ui.py          # UI utilities
│
├── src/                     # Backend Layer
│   ├── config.py            # Global configuration
│   │
│   ├── ingestion/           # Input Processing
│   │   ├── media_loader.py  # PDF & Image loading
│   │   └── video_proc.py    # Video frame extraction
│   │
│   ├── engines/             # AI Engines
│   │   ├── ocr_engine.py    # Tesseract OCR wrapper
│   │   ├── llm_extractor.py # DeepSeek LLM wrapper
│   │   ├── layout_engine.py # LayoutLMv3 wrapper
│   │   └── vqa_engine.py    # Florence-2 wrapper
│   │
│   └── schemas/             # Data Models
│       └── output.py        # Pydantic schemas
│
└── tests/                   # Test Suite
    └── test_ingestion.py    # Unit tests
```

---

## 🎯 Use Cases

### 1. KTP (Indonesian ID Card) Extraction
Extract NIK, Name, Address, DOB, etc.

### 2. Invoice Processing
Extract Invoice Number, Date, Amount, Tax, Vendor details

### 3. Receipt Digitization
Extract Store Name, Items, Total, Payment Method

### 4. Form Processing
Extract any custom fields from forms, applications, surveys

### 5. Document Archiving
Convert physical documents to searchable JSON data

---

## 🔒 Security Best Practices

- ✅ **No Hardcoded Secrets**: API keys via environment variables
- ✅ **User-Provided Keys**: Each user inputs their own API key
- ✅ **Password-Masked Input**: API keys hidden in UI
- ✅ **Git-Safe**: `.env` excluded from version control
- ✅ **Docker Secrets**: Environment variables in containers

---

## � Deployment Options

### Cloud Platforms

- **AWS ECS/Fargate**: Container orchestration
- **Google Cloud Run**: Serverless containers
- **Azure Container Instances**: Managed containers
- **Heroku**: Container registry deployment

### Self-Hosted

- **VPS**: DigitalOcean, Linode, Vultr
- **On-Premise**: Internal servers
- **Kubernetes**: Scalable orchestration

---

## 🧪 Testing

```bash
# Run unit tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_ingestion.py -v

# Test with coverage
python -m pytest --cov=src tests/
```

---

## 🛠️ Development

### Adding New Extraction Templates

1. Create template in `src/templates/`
2. Define field patterns and validation rules
3. Add to template matcher logic
4. Test with sample documents

### Customizing AI Prompts

Edit prompts in `src/engines/llm_extractor.py`:
- `clean_text()`: Text cleaning prompt
- `extract_fields()`: Field extraction prompt

---

## 📊 Performance

### Typical Processing Times

- **OCR Extraction**: 1-3 seconds
- **AI Text Cleaning**: 2-5 seconds
- **Field Extraction**: 3-7 seconds
- **Total**: ~10-15 seconds per document

### Optimization Tips

- Use Docker for consistent performance
- Deploy on GPU for faster AI inference
- Batch process multiple documents
- Cache frequently extracted templates

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **DeepSeek** for powerful LLM API
- **Tesseract** for robust OCR engine
- **Streamlit** for amazing UI framework
- **Hugging Face** for Transformers library

---

## 📧 Support

For questions or issues:
- Open an issue on GitHub
- Check existing documentation
- Review walkthrough guides

---

## 🎉 Quick Start

```bash
# 1. Clone and setup
git clone https://github.com/yourusername/sentra-idp.git
cd sentra-idp
cp .env.example .env

# 2. Add your API key to .env
echo "DEEPSEEK_API_KEY=sk-your-key-here" >> .env

# 3. Run with Docker
docker-compose up -d

# 4. Open browser
# http://localhost:8501
```

**That's it! Start extracting! 🚀**

---

**Built with ❤️ for intelligent document processing**
