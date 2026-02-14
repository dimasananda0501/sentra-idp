@echo off
echo Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo Failed to create virtual environment. detailed error above.
    pause
    exit /b %errorlevel%
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Setup Complete!
echo You can now run the notebooks using 'jupyter notebook' or 'code .'
pause
