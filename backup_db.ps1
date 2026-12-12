$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
New-Item -ItemType Directory -Force -Path "$PWD\backups" | Out-Null
Copy-Item "$PWD\python_service\innerforge.db" "$PWD\backups\innerforge_$stamp.db" -Force
Write-Host "Database backed up to backups\innerforge_$stamp.db" -ForegroundColor Green