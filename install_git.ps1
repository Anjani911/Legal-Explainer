# PowerShell script to install Git and add to PATH

Write-Host "Installing Git for Windows..." -ForegroundColor Green
Write-Host ""

try {
    # Try to install Git using winget
    Write-Host "Attempting to install Git using winget..." -ForegroundColor Yellow
    winget install --id Git.Git -e --source winget
    
    # Wait a moment for installation to complete
    Start-Sleep -Seconds 5
    
    # Check if Git was installed
    $gitPath = "C:\Program Files\Git\bin\git.exe"
    if (Test-Path $gitPath) {
        Write-Host "Git installed successfully!" -ForegroundColor Green
        
        # Add Git to PATH for current session
        $env:PATH += ";C:\Program Files\Git\bin"
        
        # Test Git
        & $gitPath --version
        
        Write-Host ""
        Write-Host "Git is now available. You can proceed with pushing to GitHub." -ForegroundColor Green
        
    } else {
        Write-Host "Git installation may have failed or is in a different location." -ForegroundColor Red
        Write-Host "Please manually install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    }
    
} catch {
    Write-Host "Error occurred during installation: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Manual installation steps:" -ForegroundColor Yellow
    Write-Host "1. Open browser and go to: https://git-scm.com/download/win" -ForegroundColor White
    Write-Host "2. Download and run the Git installer" -ForegroundColor White
    Write-Host "3. Use default installation options" -ForegroundColor White
    Write-Host "4. Restart PowerShell/Terminal" -ForegroundColor White
    Write-Host "5. Run: git --version to verify installation" -ForegroundColor White
}

Write-Host ""
Write-Host "After Git is installed, run these commands to push to GitHub:" -ForegroundColor Cyan
Write-Host "cd 'd:\Legal explainer'" -ForegroundColor White
Write-Host "git init" -ForegroundColor White
Write-Host "git remote add origin https://github.com/Anjani911/Legal-Explainer.git" -ForegroundColor White
Write-Host "git add ." -ForegroundColor White
Write-Host 'git commit -m "Initial commit: Legal Explainer project"' -ForegroundColor White
Write-Host "git branch -M main" -ForegroundColor White
Write-Host "git push -u origin main" -ForegroundColor White