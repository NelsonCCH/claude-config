# Claude Code's Remote Control server, kept running, so this PC can be reached from the phone before anyone signs in to
# Windows. Started at boot by the "Claude Remote" scheduled task (install.ps1; no window, no stored password: S4U logon).
# It is not the desktop app: conversations of the app do not come back through it, new ones start here.
# Stop: Stop-ScheduledTask 'Claude Remote'. Try it by hand for a minute: service.ps1 -Seconds 60
# The folder: one Nelson has trusted in Claude Code, and not one that the desktop app serves (Documents\GitHub): the
# server refuses both. From here a conversation can work on any project by its full path.
param([int]$Seconds = 0, [string]$Name = 'PC at boot', [string]$Folder = 'C:\Users\Nelson\Documents\GitHub\home-control')
$ErrorActionPreference = 'Continue'
$claude = Join-Path $env:USERPROFILE '.local\bin\claude.exe'
$logs = Join-Path $env:USERPROFILE '.claude\remote-control'
New-Item -ItemType Directory -Force $logs | Out-Null
$log = Join-Path $logs 'service.log'
# Started from within Claude Code (a try), the child must not take itself for a part of that session.
Get-ChildItem env: | Where-Object Name -match '^(CLAUDE|ANTHROPIC|MCP_)' | ForEach-Object { Remove-Item "env:$($_.Name)" }

$until = if ($Seconds) { (Get-Date).AddSeconds($Seconds) } else { [DateTime]::MaxValue }
while ((Get-Date) -lt $until) {
    $start = @{
        FilePath               = $claude
        ArgumentList           = "remote-control --spawn=same-dir --name `"$Name`"" # without --spawn it waits for an answer
        WorkingDirectory       = $Folder
        RedirectStandardOutput = Join-Path $logs 'server.out'
        RedirectStandardError  = Join-Path $logs 'server.err'
        WindowStyle            = 'Hidden'
        PassThru               = $true
    }
    $server = Start-Process @start
    Add-Content $log "$(Get-Date -Format s) started, pid $($server.Id), Windows session $((Get-Process -Id $PID).SessionId)"
    while (-not $server.HasExited -and (Get-Date) -lt $until) { Start-Sleep 5 }
    if ($server.HasExited) {
        # It ends by itself after some ten minutes without network, and at once when it is not signed in.
        Add-Content $log "$(Get-Date -Format s) ended with code $($server.ExitCode); again in 60 s"
        if (-not $Seconds) { Start-Sleep 60 } else { break }
    }
    else {
        taskkill /PID $server.Id /T /F | Out-Null
        Add-Content $log "$(Get-Date -Format s) try over, stopped"
    }
}
