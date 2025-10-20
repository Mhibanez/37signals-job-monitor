
# PowerShell script to set up a scheduled task for the job monitor on Windows.

# Get the script's directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = (Resolve-Path "$scriptDir\..").Path

# Configuration
$taskName = "Job Monitor"
$taskDescription = "Runs the Python job monitor script twice daily."
$pythonPath = "python.exe" # Assumes python is in the system PATH
$scriptPath = "$projectRoot\src\job_monitor.py"
$configFile = "$projectRoot\config.json"
$workingDirectory = $projectRoot

# Triggers (6am and 6pm)
$trigger1 = New-ScheduledTaskTrigger -Daily -At 6am
$trigger2 = New-ScheduledTaskTrigger -Daily -At 6pm

# Action
$action = New-ScheduledTaskAction -Execute $pythonPath -Argument "`"$scriptPath`" --config `"$configFile`"" -WorkingDirectory $workingDirectory

# Settings
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Registration
Write-Host "This script will create a scheduled task to run the job monitor."
Write-Host "Please run this script as an Administrator."

# Check for admin rights
if (-NOT ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Warning "Administrator rights required. Please re-run this script as an Administrator."
    exit 1
}

# Unregister existing task if it exists
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
    Write-Host "Found existing task. Removing it before creating a new one."
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
}

Write-Host "Registering scheduled task '$taskName'..."

Register-ScheduledTask -TaskName $taskName -Description $taskDescription -Action $action -Trigger $trigger1, $trigger2 -Settings $settings -RunLevel Highest

Write-Host "Task '$taskName' created successfully."
Write-Host "It will run at 6:00 AM and 6:00 PM daily."
