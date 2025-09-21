@echo off
echo Setting up Git repository for Legal Explainer...

REM Initialize git repository
git init

REM Add remote repository
git remote add origin https://github.com/Anjani911/Legal-Explainer.git

REM Add all files to staging
git add .

REM Commit the files
git commit -m "Initial commit: Legal Explainer AI-powered contract analysis tool

- Complete Streamlit application for contract analysis
- PDF and image text extraction using PyMuPDF and Tesseract OCR
- AI-powered summaries using Hugging Face Falcon-7B
- Risk detection with regex patterns for various clause types
- Q&A system with SentenceTransformers and FAISS vector search
- Clause-by-clause analysis with plain language explanations
- PDF export functionality for analysis reports
- Responsive UI with separate CSS styling
- Comprehensive error handling and fallback strategies"

REM Push to GitHub
git branch -M main
git push -u origin main

echo.
echo Repository setup complete!
echo Your Legal Explainer project has been pushed to:
echo https://github.com/Anjani911/Legal-Explainer.git
pause