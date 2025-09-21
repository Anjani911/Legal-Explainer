@echo off
echo ========================================
echo Legal Explainer - GitHub Push Script
echo ========================================
echo.

REM Check if Git is installed
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Git is not installed or not in PATH
    echo.
    echo Please install Git first:
    echo 1. Go to: https://git-scm.com/download/win
    echo 2. Download and install Git for Windows
    echo 3. Choose "Add Git to PATH" during installation
    echo 4. Restart Command Prompt/PowerShell
    echo 5. Run this script again
    echo.
    pause
    exit /b 1
)

echo Git is installed. Proceeding with push...
echo.

REM Navigate to project directory
cd /d "d:\Legal explainer"

REM Initialize repository
echo Initializing Git repository...
git init

REM Configure Git
echo Configuring Git...
git config user.name "Anjani911"
set /p email="Enter your email address: "
git config user.email "%email%"

REM Add remote
echo Adding remote repository...
git remote add origin https://github.com/Anjani911/Legal-Explainer.git

REM Stage files
echo Adding files to staging...
git add .

REM Commit
echo Creating commit...
git commit -m "Initial commit: Legal Explainer - AI-powered contract analysis app with Streamlit, PyMuPDF, Tesseract OCR, Falcon-7B, and FAISS vector search"

REM Set main branch
echo Setting main branch...
git branch -M main

REM Push to GitHub
echo.
echo ========================================
echo PUSHING TO GITHUB
echo ========================================
echo.
echo You will be prompted for authentication:
echo Username: Anjani911
echo Password: Use your GitHub Personal Access Token
echo.
echo To create a token:
echo 1. Go to: https://github.com/settings/tokens
echo 2. Generate new token (classic)
echo 3. Select 'repo' scope
echo 4. Copy and use as password
echo.
pause

git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo SUCCESS! 
    echo ========================================
    echo Your Legal Explainer is now on GitHub:
    echo https://github.com/Anjani911/Legal-Explainer.git
) else (
    echo.
    echo ========================================
    echo PUSH FAILED
    echo ========================================
    echo Common issues:
    echo 1. Wrong authentication credentials
    echo 2. Repository doesn't exist
    echo 3. Network connection issues
)

echo.
pause