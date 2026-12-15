$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-15-live-4k-gevg-lcd.txt'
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

    Run-Cmd "EXPOSE /dev/z50-* & /run/z50-log IN CHROOT" "sh mkdir -p /run/z50-x/root/run/z50-log && (mount | grep -q '/run/z50-x/root/run/z50-log' || mount --bind /run/z50-log /run/z50-x/root/run/z50-log) && ls -la /run/z50-x/root/run/z50-log/H10TABLE.BIN" 10
    Run-Cmd "STAGE play4k.py INTO H264TEST" "sh cp /run/play4k.py /run/z50-log/H264TEST/play4k.py && ls -la /run/z50-log/H264TEST/play4k.py" 10
    Run-Cmd "CHECK /dev/z50-* IN USER" "user ls -la /dev/z50* /media/Card/H264TEST/play4k.py 2>&1" 10
    Run-Cmd "4K STREAM DECODE ONLY (HC06TEST.264, 8 frames)" "user python3 /media/Card/H264TEST/play4k.py /media/Card/H264TEST/HC06TEST.264 8 0" 30
    Run-Cmd "4K STREAM DECODE + HARDWARE GEVG LCD BLIT (HC06TEST.264, 8 frames)" "user python3 /media/Card/H264TEST/play4k.py /media/Card/H264TEST/HC06TEST.264 8 1" 30
    Run-Cmd "INTERRUPTS AFTER" "cat /proc/interrupts" 10
    Run-Cmd "DMESG TAIL" "dmesg 20" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
