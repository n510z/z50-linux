$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-13-z50play4k-lcd.txt'
$out = New-Object System.Text.StringBuilder

function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 30) {
    $hdr = "`n=== $label ==="
    Write-Host $hdr
    [void]$out.AppendLine($hdr)
    $sp.Write($cmd + "`r`n")
    $sb = New-Object System.Text.StringBuilder
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 60
        $d = $sp.ReadExisting()
        if ($d) {
            [void]$sb.Append($d)
            if ($sb.ToString() -match 'z50>\s*$') { break }
        }
    }
    $txt = $sb.ToString().Replace("`r`n", "`n").Replace("`r", "")
    Write-Host $txt
    [void]$out.AppendLine($txt)
}

try {
    $sp.Write("`r`n")
    Start-Sleep -Milliseconds 250
    [void]$sp.ReadExisting()

    Run-Cmd "LOADAVG & PROCS" "sh cat /proc/loadavg; for p in /proc/[0-9]*; do read c < `$p/comm 2>/dev/null && echo `$(basename `$p) `$c; done | head -n 45" 15
    Run-Cmd "PREP /run/z50play4k" "sh cp /run/z50-log/z50play4k /run/z50play4k && chmod +x /run/z50play4k && ls -lh /run/z50play4k /run/z50-log/H264TEST/" 10
    Run-Cmd "z50play4k --help" "sh /run/z50play4k --help 2>&1" 10
    Run-Cmd "z50play4k DECODE ONLY (HC06TEST.264, 8 frames)" "sh /run/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 8" 25
    Run-Cmd "z50play4k DECODE + HARDWARE GEVG LCD BLIT (HC06TEST.264, 8 frames)" "sh /run/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 8 -blit" 25
    Run-Cmd "z50play4k DECODE + HARDWARE GEVG LCD BLIT (BENCHUHD.264, 30 frames)" "sh /run/z50play4k -file /run/z50-log/H264TEST/BENCHUHD.264 -frames 30 -blit" 35
    Run-Cmd "INTERRUPTS AFTER" "cat /proc/interrupts" 10
    Run-Cmd "DMESG AFTER" "dmesg 20" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
