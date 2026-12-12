$latest = Get-ChildItem "$PWD\backups\innerforge_*.db" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $latest) { Write-Host "No backup found in backups\" -ForegroundColor Red; exit 1 }
Copy-Item $latest.FullName "$PWD\python_service\innerforge.db" -Force
Write-Host "Restored database from $($latest.Name)" -ForegroundColor Green