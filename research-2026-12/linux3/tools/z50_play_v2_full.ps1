$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500; $sp.WriteTimeout = 3000; $sp.DtrEnable = $true; $sp.RtsEnable = $true
$sp.Open()
$logPath = 'Z:\proshivka\linux3\runs\diag-21-v2-video-full.txt'
$out = New-Object System.Text.StringBuilder
function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 25) {
    $hdr = "`n=== $label ==="; Write-Host $hdr; [void]$out.AppendLine($hdr)
    $sp.Write($cmd + "`r`n")
    $sb = New-Object System.Text.StringBuilder
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 60
        $d = $sp.ReadExisting()
        if ($d) { [void]$sb.Append($d); if ($sb.ToString() -match 'DONE:[^\n]*\n[\s\S]*z50>\s*$' -or ($sb.ToString() -match 'z50>\s*$' -and $cmd -notmatch 'z50play4k -file')) { break } }
    }
    $txt = $sb.ToString().Replace("`r`n", "`n").Replace("`r", "")
    Write-Host $txt; [void]$out.AppendLine($txt)
}
try {
    $sp.Write("`r`n"); Start-Sleep -Milliseconds 250; [void]$sp.ReadExisting()
    Run-Cmd "PREP" "sh ls -la /run/z50play4k /run/z50-log/H264TEST/HC06TEST.264" 10
    Run-Cmd "4K + LCD (120, unpaced, FULL)" "sh /run/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 120 -blit 2>&1" 90
    Run-Cmd "4K + LCD (120, 30fps, FULL)" "sh /run/z50play4k -file /run/z50-log/H264TEST/HC06TEST.264 -frames 120 -blit -fps 30 2>&1" 90
    Run-Cmd "INTERRUPTS" "sh grep -E 'z50-h264|z50-gevg|mmc0|dwc3' /proc/interrupts" 10
    Run-Cmd "TOP" "sh top -b -n 1 | head -n 15" 10
    Run-Cmd "DMESG TAIL" "sh dmesg | tail -n 25" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
