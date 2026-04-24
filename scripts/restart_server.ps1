# Windows 重启脚本

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir

Write-Host "============================================================"
Write-Host "OpenCode MCP Server - Restarting"
Write-Host "============================================================"
Write-Host ""

$ProcessName = "python"
$CommandPattern = "src.server"

Write-Host "检查是否有正在运行的 MCP Server 进程..."
$Processes = Get-WmiObject Win32_Process -Filter "Name='$ProcessName.exe'" | Where-Object { $_.CommandLine -like "*$CommandPattern*" }

if ($Processes) {
    $PIDs = ($Processes | ForEach-Object { $_.ProcessId }) -join ', '
    Write-Host "发现正在运行的进程 PID: $PIDs"
    Write-Host "正在结束这些进程..."
    
    foreach ($Process in $Processes) {
        Stop-Process -Id $Process.ProcessId -Force
    }
    
    Start-Sleep -Seconds 2
    
    $StillRunning = Get-WmiObject Win32_Process -Filter "Name='$ProcessName.exe'" | Where-Object { $_.CommandLine -like "*$CommandPattern*" }
    if ($StillRunning) {
        Write-Host "进程未能正常结束，尝试强制结束..."
        foreach ($Process in $StillRunning) {
            Stop-Process -Id $Process.ProcessId -Force
        }
        Start-Sleep -Seconds 1
    }
    
    Write-Host "进程已结束"
} else {
    Write-Host "没有发现正在运行的 MCP Server 进程"
}

Write-Host ""
Write-Host "正在启动新的 MCP Server..."
Write-Host ""

Set-Location $ProjectRoot
python -m src.server
