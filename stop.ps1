Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Get-Process java -ErrorAction SilentlyContinue | Stop-Process -Force
Write-Host "Stopped InnerForge Python and Java servers." -ForegroundColor Yellow