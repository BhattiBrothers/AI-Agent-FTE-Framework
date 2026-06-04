# setup_scheduler.ps1
# Registers AI Employee Scheduler in Windows Task Scheduler
# Run once as Administrator

$WatcherDir = "C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\watcher"
$PythonExe  = "python"
$TaskName   = "AI-Employee-Scheduler"

Write-Host "Setting up AI Employee Scheduler in Windows Task Scheduler..." -ForegroundColor Cyan

# Action: run scheduler.py
$Action = New-ScheduledTaskAction `
    -Execute $PythonExe `
    -Argument "-m uv run python `"$WatcherDir\scheduler.py`"" `
    -WorkingDirectory $WatcherDir

# Trigger: at logon (runs when user logs in)
$Trigger = New-ScheduledTaskTrigger -AtLogOn

# Settings: restart on failure, run indefinitely
$Settings = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit (New-TimeSpan -Hours 0) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1) `
    -StartWhenAvailable

# Register the task
Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "AI Employee - runs Gmail/LinkedIn watchers and generates daily briefings" `
    -RunLevel Highest `
    -Force

Write-Host ""
Write-Host "Task '$TaskName' registered successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Commands:" -ForegroundColor Yellow
Write-Host "  Start now:  Start-ScheduledTask -TaskName '$TaskName'"
Write-Host "  Stop:       Stop-ScheduledTask  -TaskName '$TaskName'"
Write-Host "  Status:     Get-ScheduledTask   -TaskName '$TaskName' | Select-Object State"
Write-Host "  Remove:     Unregister-ScheduledTask -TaskName '$TaskName'"
