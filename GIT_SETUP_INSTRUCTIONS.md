# Git Installation and GitHub Push Instructions

## Step 1: Install Git for Windows

1. **Download Git:**
   - Go to: https://git-scm.com/download/win
   - Download the latest version for Windows
   - Run the installer (.exe file)

2. **Installation Options:**
   - Use **default settings** for most options
   - When asked about PATH environment, choose: **"Git from the command line and also from 3rd-party software"**
   - When asked about line ending conversions, choose: **"Checkout Windows-style, commit Unix-style line endings"**
   - Complete the installation

3. **Verify Installation:**
   - Open a **new** PowerShell or Command Prompt window
   - Run: `git --version`
   - You should see something like: `git version 2.x.x.windows.x`

## Step 2: Push to GitHub

After Git is installed, open PowerShell in the project directory and run these commands:

```powershell
# Navigate to project directory
cd "d:\Legal explainer"

# Initialize Git repository
git init

# Configure Git (replace with your actual email)
git config user.name "Anjani911"
git config user.email "your-email@example.com"

# Add remote repository
git remote add origin https://github.com/Anjani911/Legal-Explainer.git

# Add all files to staging
git add .

# Create initial commit
git commit -m "Initial commit: Legal Explainer - AI-powered contract analysis app

- Complete Streamlit application for contract analysis
- PDF and image text extraction using PyMuPDF and Tesseract OCR  
- AI-powered summaries using Hugging Face Falcon-7B
- Risk detection with regex patterns for various clause types
- Q&A system with SentenceTransformers and FAISS vector search
- Clause-by-clause analysis with plain language explanations
- PDF export functionality for analysis reports
- Responsive UI with separate CSS styling
- Comprehensive error handling and fallback strategies"

# Set main branch and push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Authentication

When you run `git push`, you might be prompted for authentication:

1. **GitHub Username:** Enter `Anjani911`
2. **Password:** You'll need to use a **Personal Access Token** instead of your password
   - Go to: https://github.com/settings/tokens
   - Click "Generate new token (classic)"
   - Give it a name like "Legal Explainer Upload"
   - Select scopes: `repo` (full control of private repositories)
   - Copy the token and use it as your password

## Alternative: Use GitHub Desktop

If command line seems complex:
1. Download GitHub Desktop: https://desktop.github.com/
2. Sign in with your GitHub account
3. Clone the repository: https://github.com/Anjani911/Legal-Explainer.git
4. Copy all your project files to the cloned folder
5. Commit and push using the GUI

## Project Files Ready for Upload

Your Legal Explainer project includes:
- ✅ `app.py` - Main Streamlit application
- ✅ `utils/` - Text extraction, processing, and risk detection
- ✅ `models/` - AI integration with Falcon-7B
- ✅ `assets/` - CSS styling
- ✅ `requirements.txt` - All dependencies
- ✅ `README.md` - Comprehensive documentation
- ✅ `LICENSE` - MIT license
- ✅ `.gitignore` - Proper Git ignore rules

Once Git is installed and you run the commands above, your Legal Explainer will be live on GitHub! 🚀