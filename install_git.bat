@echo off
echo Installing Git for Windows...
echo.

REM Try to install Git using winget
echo Attempting to install Git using winget...
winget install --id Git.Git -e --source winget

REM Check if Git was installed successfully
echo.
echo Checking Git installation...
"C:\Program Files\Git\bin\git.exe" --version

REM Add Git to PATH for current session
echo.
echo Adding Git to PATH for current session...
set PATH=%PATH%;C:\Program Files\Git\bin

REM Display current PATH
echo.
echo Current PATH includes:
echo %PATH% | findstr Git

echo.
echo If Git installation failed, please:
echo 1. Download Git from: https://git-scm.com/download/win
echo 2. Run the installer with default settings
echo 3. Restart your terminal/command prompt
echo 4. Run this script again

pause