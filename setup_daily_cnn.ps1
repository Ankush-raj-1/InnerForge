$taskName = "InnerForge_Daily_CNN_Train"
$pyExe = (Get-Command python).Source
$scriptPath = Join-Path $PSScriptRoot "ml_vision\cnn_trainer.py"

$action = New-ScheduledTaskAction -Execute $pyExe -Argument "`"$scriptPath`"" -WorkingDirectory $PSScriptRoot
$trigger = New-ScheduledTaskTrigger -Daily -At 2:00AM
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Write-Host "Scheduled daily CNN + Simple Vision auto-training at 2:00 AM." -ForegroundColor Green