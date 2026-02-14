@echo off
echo ========================================
echo Installing Poppler for PDF Support
echo ========================================
echo.

REM Create poppler directory in project
set POPPLER_DIR=%~dp0poppler
if not exist "%POPPLER_DIR%" mkdir "%POPPLER_DIR%"

echo Downloading Poppler...
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://github.com/oschwartz10612/poppler-windows/releases/download/v24.08.0-0/Release-24.08.0-0.zip' -OutFile 'poppler.zip'}"

if not exist "poppler.zip" (
    echo ERROR: Failed to download Poppler
    echo Please download manually from: https://github.com/oschwartz10612/poppler-windows/releases/
    pause
    exit /b 1
)

echo Extracting Poppler...
powershell -Command "Expand-Archive -Path 'poppler.zip' -DestinationPath '%POPPLER_DIR%' -Force"

echo Cleaning up...
del poppler.zip

echo.
echo ========================================
echo Poppler installed successfully!
echo ========================================
echo.
echo Location: %POPPLER_DIR%\poppler-24.08.0\Library\bin
echo.
echo To use PDF support, add this to your PATH or restart the application.
echo.
pause
