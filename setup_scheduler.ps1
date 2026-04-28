# Schedule Clockify Auto-Logger to run every Friday at 3 PM
# This script sets up a Windows Task Scheduler task

$taskName = "Clockify Auto Logger"
$scriptPath = "$PSScriptRoot\clockify_auto_log_notify.py"
$pythonPath = "$PSScriptRoot\venv\Scripts\python.exe"
$workingDir = $PSScriptRoot

# Check if Python venv exists
if (-not (Test-Path $pythonPath)) {
    Write-Host "❌ Python virtual environment not found at: $pythonPath" -ForegroundColor Red
    Write-Host "Please run setup first or update the path." -ForegroundColor Yellow
    exit 1
}

# Check if script exists
if (-not (Test-Path $scriptPath)) {
    Write-Host "❌ Script not found at: $scriptPath" -ForegroundColor Red
    exit 1
}

Write-Host "Setting up scheduled task: $taskName" -ForegroundColor Cyan
Write-Host ""

# Remove existing task if it exists
$existingTask = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "Found existing task. Removing it..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
}

# Create task action (what to run)
$action = New-ScheduledTaskAction `
    -Execute $pythonPath `
    -Argument "`"$scriptPath`"" `
    -WorkingDirectory $workingDir

# Create task trigger (when to run: every Friday at 3 PM)
$trigger = New-ScheduledTaskTrigger `
    -Weekly `
    -DaysOfWeek Friday `
    -At 3pm

# Create task settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable

# Get current user for task principal
$principal = New-ScheduledTaskPrincipal `
    -UserId $env:USERNAME `
    -LogonType S4U `
    -RunLevel Limited

# Register the scheduled task
try {
    Register-ScheduledTask `
        -TaskName $taskName `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Principal $principal `
        -Description "Automatically logs hours to Clockify every Friday at 3 PM and sends a notification email" `
        -ErrorAction Stop
    
    Write-Host ""
    Write-Host "✅ SUCCESS! Scheduled task created." -ForegroundColor Green
    Write-Host ""
    Write-Host "Task Details:" -ForegroundColor Cyan
    Write-Host "  Name: $taskName"
    Write-Host "  Schedule: Every Friday at 3:00 PM"
    Write-Host "  Script: $scriptPath"
    Write-Host "  Python: $pythonPath"
    Write-Host ""
    Write-Host "To manage this task:" -ForegroundColor Yellow
    Write-Host "  • Open Task Scheduler (taskschd.msc)"
    Write-Host "  • Find '$taskName' in the task list"
    Write-Host "  • Right-click to run, edit, or disable"
    Write-Host ""
    Write-Host "To test the task now:" -ForegroundColor Yellow
    Write-Host "  Start-ScheduledTask -TaskName '$taskName'" -ForegroundColor White
    Write-Host ""
    
    # Ask if user wants to run it now
    $runNow = Read-Host "Do you want to run the task now to test it? (y/n)"
    if ($runNow -eq 'y' -or $runNow -eq 'Y') {
        Write-Host ""
        Write-Host "Running task now..." -ForegroundColor Cyan
        Start-ScheduledTask -TaskName $taskName
        Write-Host "✅ Task started. Check the output above." -ForegroundColor Green
    }
    
} catch {
    Write-Host ""
    Write-Host "❌ ERROR: Failed to create scheduled task." -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
