$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-16-h264-and-gevg-check.txt'
$out = New-Object System.Text.StringBuilder

function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 25) {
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

    Run-Cmd "H264 DMA PROBE" "cat /sys/devices/platform/24070000.video-codec/dma_probe" 10
    Run-Cmd "GEVG DMA PROBE" "cat /sys/devices/platform/20180000.graphics/dma_probe" 10
    Run-Cmd "H264 TEST_CORE sequence-after-lcd" "write /sys/devices/platform/24070000.video-codec/test_core sequence-after-lcd" 25
    Run-Cmd "DMESG AFTER H264" "dmesg 15" 10
    Run-Cmd "GEVG TEST_DRAW" "write /sys/devices/platform/20180000.graphics/test_draw 1" 15
    Run-Cmd "DMESG AFTER GEVG" "dmesg 15" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
