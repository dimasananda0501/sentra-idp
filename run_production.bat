@echo off
echo ===================================================
echo   Sentra-IDP Production Launcher
echo ===================================================
echo.
echo This script will launch the application in PRODUCTION mode.
echo It will attempt to load:
echo  1. LayoutLMv3 (Document Layout Analysis)
echo  2. Florence-2 (Visual Question Answering)
echo.
echo NOTE: First run will download ~2-3GB of models.
echo NOTE: Ensure you have Tesseract OCR installed and in your PATH.
echo.

set USE_MOCK_MODELS=false
set STREAMLIT_SERVER_PORT=8501

echo Checking dependencies...
python -c "import torch; import transformers; import pytesseract; print('✅ Core dependencies found')"
if %errorlevel% neq 0 (
    echo ❌ Missing dependencies! 
    echo Please run: pip install -r requirements.txt
    pause
    exit /b
)

echo.
echo 🚀 Launching Streamlit...
streamlit run app/main.py

pause
