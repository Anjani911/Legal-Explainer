# Manual Git Commands to Push Legal Explainer to GitHub

## Prerequisites
Make sure Git is installed. If not, download from: https://git-scm.com/download/win

## Step-by-Step Commands

Open PowerShell as Administrator and run these commands one by one:

```powershell
# 1. Navigate to your project directory
cd "d:\Legal explainer"

# 2. Initialize Git repository
git init

# 3. Configure Git with your details (replace email with your actual email)
git config user.name "Anjani911"
git config user.email "your-email@example.com"

# 4. Add the remote repository
git remote add origin https://github.com/Anjani911/Legal-Explainer.git

# 5. Add all files to staging area
git add .

# 6. Check what files are staged (optional verification step)
git status

# 7. Create the initial commit
git commit -m "Initial commit: Legal Explainer - AI-powered contract analysis app

Features:
- Streamlit web application for contract analysis
- PDF text extraction with PyMuPDF and Tesseract OCR
- AI-powered summaries using Falcon-7B model
- Risk detection with comprehensive regex patterns
- Q&A system with SentenceTransformers and FAISS
- Clause analysis with plain language explanations
- PDF export functionality for reports
- Responsive UI with external CSS styling
- Error handling and fallback strategies
- Fixed Tesseract test script"

# 8. Set the main branch
git branch -M main

# 9. Push to GitHub (you'll be prompted for authentication)
git push -u origin main
```

## Authentication Notes

When you run `git push`, GitHub will ask for:
- **Username:** `Anjani911`
- **Password:** Use a Personal Access Token (not your GitHub password)

To create a Personal Access Token:
1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Name it "Legal Explainer Upload"
4. Select scope: `repo` (Full control of private repositories)
5. Copy the token and use it as your password

## Files Being Uploaded

Your project includes:
✅ app.py - Main Streamlit application
✅ utils/ - Text processing utilities
✅ models/ - AI model integration
✅ assets/ - CSS styling
✅ requirements.txt - Dependencies
✅ README.md - Documentation
✅ LICENSE - MIT license
✅ .gitignore - Git ignore rules
✅ test_tesseract.py - Fixed OCR test script
✅ Setup scripts and instructions

## Troubleshooting

If you get "git is not recognized":
1. Restart PowerShell after installing Git
2. Or use full path: `"C:\Program Files\Git\bin\git.exe"` instead of just `git`

If push fails with authentication error:
- Make sure you're using Personal Access Token, not password
- Check that the repository exists at: https://github.com/Anjani911/Legal-Explainer.git

## Success!
Once completed, your Legal Explainer will be live at:
🚀 https://github.com/Anjani911/Legal-Explainer.git