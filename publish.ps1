param([string]$Msg = "Update InnerForge")
Write-Host "=== Running Real-Browser Verification Gate BEFORE Push ===" -ForegroundColor Cyan
python verify_site.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "ABORTED: verify_site.py failed! Fix errors before pushing to GitHub/Render." -ForegroundColor Red
    exit 1
}
git add -A
git commit -m $Msg
git push origin main
Write-Host "Published verified build cleanly!" -ForegroundColor Green