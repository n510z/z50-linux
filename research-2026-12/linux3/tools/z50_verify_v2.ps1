$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500; $sp.WriteTimeout = 3000; $sp.DtrEnable = $true; $sp.RtsEnable = $true
$sp.Open()
$logPath = 'Z:\proshivka\linux3\runs\diag-19-v2-verify.txt'
$out = New-Object System.Text.StringBuilder
function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 25) {
    $hdr = "`n=== $label ==="; Write-Host $hdr; [void]$out.AppendLine($hdr)
    $sp.Write($cmd + "`r`n")
    $sb = New-Object System.Text.StringBuilder
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 60
        $d = $sp.ReadExisting()
        if ($d) { [void]$sb.Append($d); if ($sb.ToString() -match 'z50>\s*$') { break } }
    }
    $txt = $sb.ToString().Replace("`r`n", "`n").Replace("`r", "")
    Write-Host $txt; [void]$out.AppendLine($txt)
}
try {
    $sp.Write("`r`n"); Start-Sleep -Milliseconds 250; [void]$sp.ReadExisting()
    Run-Cmd "VERSION + UPTIME" "sh cat /proc/version; cat /proc/uptime; cat /proc/loadavg" 10
    Run-Cmd "BOOT STAGES" "sh dmesg | grep -E 'z50-h264 linux3|z50-gevg linux3|CLKSEL 0x0428100c|core clock|desktop.x11-ready|desktop.mount-ready|display.first-frame|Run /init' " 15
    Run-Cmd "SD CLKSEL" "peek 0x0428100c" 5
    Run-Cmd "PERF SD #1" "perf sd" 25
    Run-Cmd "PERF SD #2" "perf sd" 25
    Run-Cmd "CPU IDLE PROFILE (3s)" "user python3 /media/Card/H264TEST/topcpu.py" 20
    Run-Cmd "PROCS" "sh for p in /proc/[0-9]*; do c=`$(tr '\0' ' ' < `$p/cmdline 2>/dev/null); [ -n `"`$c`" ] && echo `"`${p#/proc/} `$c`"; done | grep -vE 'kworker' | head -n 40" 10
    Run-Cmd "4K DECODE ONLY (HC06TEST, 8 frames)" "sh /run/z50-log/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 8" 30
    Run-Cmd "4K DECODE + GEVG -> LCD (HC06TEST, 8 frames)" "sh /run/z50-log/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 8 -blit" 30
    Run-Cmd "4K DECODE + GEVG -> LCD (HC06TEST, 120 frames)" "sh /run/z50-log/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 120 -blit" 60
    Run-Cmd "INTERRUPTS" "cat /proc/interrupts" 10
    Run-Cmd "DMESG TAIL" "sh dmesg | grep -E 'z50-h264|z50-gevg|GEVG' | tail -n 25" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
