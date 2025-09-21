# PowerShell script to setup Git repository for Legal Explainer

Write-Host "Setting up Git repository for Legal Explainer..." -ForegroundColor Green

try {
    # Initialize git repository
    Write-Host "Initializing git repository..." -ForegroundColor Yellow
    git init
    
    # Add remote repository
    Write-Host "Adding remote repository..." -ForegroundColor Yellow
    git remote add origin https://github.com/Anjani911/Legal-Explainer.git
    
    # Add all files to staging
    Write-Host "Adding files to staging..." -ForegroundColor Yellow
    git add .
    
    # Commit the files
    Write-Host "Committing files..." -ForegroundColor Yellow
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
    
    # Push to GitHub
    Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
    git branch -M main
    git push -u origin main
    
    Write-Host ""
    Write-Host "Repository setup complete!" -ForegroundColor Green
    Write-Host "Your Legal Explainer project has been pushed to:" -ForegroundColor Green
    Write-Host "https://github.com/Anjani911/Legal-Explainer.git" -ForegroundColor Cyan
    
} catch {
    Write-Host "Error occurred: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Please run the commands manually:" -ForegroundColor Yellow
    Write-Host "git init" -ForegroundColor White
    Write-Host "git remote add origin https://github.com/Anjani911/Legal-Explainer.git" -ForegroundColor White
    Write-Host "git add ." -ForegroundColor White
    Write-Host 'git commit -m "Initial commit: Legal Explainer project"' -ForegroundColor White
    Write-Host "git branch -M main" -ForegroundColor White
    Write-Host "git push -u origin main" -ForegroundColor White
}

Read-Host "Press Enter to continue"