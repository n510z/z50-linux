$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500; $sp.WriteTimeout = 3000; $sp.DtrEnable = $true; $sp.RtsEnable = $true
$sp.Open()
$logPath = 'Z:\proshivka\linux3\runs\diag-20-v2-video.txt'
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
    Run-Cmd "PREP" "sh cp /run/z50-log/z50play4k /run/z50play4k && chmod 755 /run/z50play4k && ls -la /run/z50play4k" 15
    Run-Cmd "4K DECODE ONLY (8)" "sh /run/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 8 2>&1 | tail -n 15" 30
    Run-Cmd "4K DECODE + GEVG LCD (8)" "sh /run/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 8 -blit 2>&1 | tail -n 15" 30
    Run-Cmd "4K DECODE + GEVG LCD (120, 30fps pacing)" "sh /run/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 120 -blit -fps 30 2>&1 | tail -n 15" 60
    Run-Cmd "INTERRUPTS" "sh grep -E 'z50-h264|mmc0|dwc3' /proc/interrupts" 10
    Run-Cmd "DMESG TAIL" "sh dmesg | grep -E 'z50-h264|z50-gevg|GEVG' | tail -n 20" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
