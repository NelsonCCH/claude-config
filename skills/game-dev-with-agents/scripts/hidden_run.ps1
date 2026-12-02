# Run any program on a separate, hidden Windows desktop and wait for it: nothing appears on Nelson's screen, but the
# GPU still renders, so windowed screenshot / capture runs work. Works for any engine build or editor CLI.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File hidden_run.ps1 <exe> [args...]
#
# Example (Godot; --log-file because stdout is not visible from the hidden desktop):
#   powershell -NoProfile -ExecutionPolicy Bypass -File hidden_run.ps1 godot_console --path game --audio-driver Dummy `
#       --log-file C:\temp\run.log -- --shot=shots/x.png
# Moving a window off-screen does not work (engines clamp window positions onto a monitor), hence the desktop.
# Mute audio with the engine's own option (Godot: --audio-driver Dummy; Unity: -nosound may not exist, mute in code).
param([Parameter(Mandatory = $true, Position = 0)][string]$Exe, [Parameter(ValueFromRemainingArguments = $true)]$Rest)
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class HiddenDesktop {
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
  struct STARTUPINFO { public int cb; public string lpReserved; public string lpDesktop; public string lpTitle;
    public int dwX, dwY, dwXSize, dwYSize, dwXCountChars, dwYCountChars, dwFillAttribute, dwFlags;
    public short wShowWindow, cbReserved2; public IntPtr lpReserved2, hStdInput, hStdOutput, hStdError; }
  [StructLayout(LayoutKind.Sequential)]
  struct PROCESS_INFORMATION { public IntPtr hProcess, hThread; public int dwProcessId, dwThreadId; }
  [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
  static extern IntPtr CreateDesktop(string name, IntPtr dev, IntPtr mode, int flags, uint access, IntPtr sa);
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
  static extern bool CreateProcess(string app, string cmd, IntPtr pa, IntPtr ta, bool inherit, uint flags,
    IntPtr env, string dir, ref STARTUPINFO si, out PROCESS_INFORMATION pi);
  [DllImport("kernel32.dll")] static extern uint WaitForSingleObject(IntPtr h, uint ms);
  [DllImport("kernel32.dll")] static extern bool GetExitCodeProcess(IntPtr h, out uint code);
  public static int Run(string cmd, string dir) {
    IntPtr desk = CreateDesktop("AgentTestDesktop", IntPtr.Zero, IntPtr.Zero, 0, 0x10000000, IntPtr.Zero);  // GENERIC_ALL
    if (desk == IntPtr.Zero) throw new Exception("CreateDesktop failed: " + Marshal.GetLastWin32Error());
    var si = new STARTUPINFO(); si.cb = Marshal.SizeOf(si); si.lpDesktop = "AgentTestDesktop";
    PROCESS_INFORMATION pi;
    if (!CreateProcess(null, cmd, IntPtr.Zero, IntPtr.Zero, false, 0x08000000, IntPtr.Zero, dir, ref si, out pi))  // CREATE_NO_WINDOW
      throw new Exception("CreateProcess failed: " + Marshal.GetLastWin32Error());
    WaitForSingleObject(pi.hProcess, 0xFFFFFFFF);
    uint code; GetExitCodeProcess(pi.hProcess, out code);
    return (int)code;
  }
}
"@
$cmdExe = (Get-Command $Exe -ErrorAction Stop).Source
$quoted = ($Rest | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join ' '
$env:AGENT_HIDDEN_RUN = '1'  # lets the game know this windowed run is hidden (see SKILL.md, "test guard")
exit [HiddenDesktop]::Run("`"$cmdExe`" $quoted", (Get-Location).Path)
