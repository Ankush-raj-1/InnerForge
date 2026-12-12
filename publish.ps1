param([string]$msg = "Update InnerForge")
if ((Split-Path -Leaf $PWD) -eq "java_backend") { Set-Location .. }
$env:Path += ";C:\Program Files\Git\cmd"
git add .
git commit -m $msg
git push origin main
Write-Host "Pushed to GitHub! Render will auto-update your live site & app in 1-2 minutes." -ForegroundColor Green