# Run once in an ADMINISTRATOR PowerShell: registers the "Claude Remote" task that starts service.ps1 at boot, without a
# window and without a stored password (S4U logon, the same setup as the Cat Cam and Kuku tasks), and starts it.
# Remove it with: Unregister-ScheduledTask 'Claude Remote'
$ErrorActionPreference = 'Stop'
$name = 'Claude Remote'
$settings = @{
    ExecutionTimeLimit         = [TimeSpan]::Zero
    RestartCount               = 999
    RestartInterval            = New-TimeSpan -Minutes 1
    AllowStartIfOnBatteries    = $true
    DontStopIfGoingOnBatteries = $true
    MultipleInstances          = 'IgnoreNew'
}
$action = @{
    Execute          = 'C:\Program Files\PowerShell\7\pwsh.exe'
    Argument         = "-NoProfile -NonInteractive -ExecutionPolicy Bypass -File `"$PSScriptRoot\service.ps1`""
    WorkingDirectory = $PSScriptRoot
}
$trigger = New-ScheduledTaskTrigger -AtStartup
$trigger.Delay = 'PT60S'
$task = @{
    TaskName    = $name
    Action      = New-ScheduledTaskAction @action
    Trigger     = $trigger
    Principal   = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType S4U -RunLevel Limited
    Settings    = New-ScheduledTaskSettingsSet @settings
    Description = 'Claude Code Remote Control before sign-in (repo claude-config, remote-control/service.ps1)'
}
Register-ScheduledTask @task -Force | Out-Null
Start-ScheduledTask -TaskName $name
Start-Sleep 5
Get-ScheduledTask -TaskName $name | Select-Object TaskName, State
Write-Host 'Claude 遙距控制已設定為開機自動啟動，並已啟動。'
