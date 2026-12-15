$ErrorActionPreference = 'Stop'
$tar = 'C:\Users\user\.gemini\antigravity\scratch\z50-vm\share\up\linux3-kernel.tar'
$idleCount = 0
$lastCpu = (Get-Process qemu-system-x86_64 -ErrorAction Stop).CPU
$sw = [Diagnostics.Stopwatch]::StartNew()

while ($sw.Elapsed.TotalMinutes -lt 180) {
    if (Test-Path -LiteralPath $tar) {
        Start-Sleep -Seconds 2
        $sz = (Get-Item -LiteralPath $tar).Length
        Write-Host ("KERNEL_TAR_READY: {0} ({1} bytes) after {2:N1}m" -f $tar, $sz, $sw.Elapsed.TotalMinutes)
        exit 0
    }
    Start-Sleep -Seconds 15
    $p = Get-Process qemu-system-x86_64 -ErrorAction SilentlyContinue
    if (-not $p) {
        Write-Host "ERROR: qemu-system-x86_64 exited!"
        exit 3
    }
    $curCpu = $p.CPU
    $delta = $curCpu - $lastCpu
    $lastCpu = $curCpu
    if ($delta -lt 1.5) {
        $idleCount++
        if ($idleCount -ge 3) {
            Write-Host ("VM_WENT_IDLE without tar after {0:N1}m (cpu delta={1:N2}s)" -f $sw.Elapsed.TotalMinutes, $delta)
            exit 2
        }
    } else {
        $idleCount = 0
    }
}
Write-Host "TIMEOUT waiting 90m"
exit 124
