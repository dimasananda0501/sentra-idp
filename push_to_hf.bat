@echo off
echo ========================================
echo Push to Hugging Face Space
echo ========================================
echo.

REM Add Hugging Face remote if not exists
git remote | findstr "space" >nul
if %errorlevel% neq 0 (
    echo Adding Hugging Face remote...
    git remote add space https://huggingface.co/spaces/dimasananda0501/sentra-idp
    echo ✅ Remote 'space' added
) else (
    echo ℹ️ Remote 'space' already exists
)

echo.
echo Current remotes:
git remote -v

echo.
echo ========================================
echo Preparing files for commit...
echo ========================================

REM Check git status
git status

echo.
echo ========================================
echo Committing changes...
echo ========================================

REM Add all files
git add .

REM Commit
git commit -m "Production ready: Flexible Mode AI extraction with Docker deployment"

echo.
echo ========================================
echo Pushing to Hugging Face...
echo ========================================

REM Push to Hugging Face Space
git push space main

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo ✅ Successfully pushed to Hugging Face!
    echo ========================================
    echo.
    echo Your space: https://huggingface.co/spaces/dimasananda0501/sentra-idp
    echo.
) else (
    echo.
    echo ========================================
    echo ❌ Push failed!
    echo ========================================
    echo.
    echo Possible issues:
    echo 1. Authentication required - run: git config credential.helper store
    echo 2. Branch mismatch - try: git push space main --force
    echo 3. Network issues - check internet connection
    echo.
)

pause
