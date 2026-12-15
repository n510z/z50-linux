$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-12-irq-4k-and-z50play4k.txt'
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

    Run-Cmd "LOADAVG NOW" "cat /proc/loadavg" 5
    Run-Cmd "INTERRUPTS BEFORE" "cat /proc/interrupts" 10
    Run-Cmd "4K RUN #1 (test_core sequence-after-lcd)" "write /sys/devices/platform/24070000.video-codec/test_core sequence-after-lcd" 25
    Run-Cmd "4K DMESG #1" "dmesg 15" 10
    Run-Cmd "4K SAMPLES #1" "cat /sys/devices/platform/24070000.video-codec/sequence_samples" 10
    Run-Cmd "INTERRUPTS AFTER #1" "cat /proc/interrupts" 10

    Run-Cmd "4K RUN #2 (reopen test!)" "write /sys/devices/platform/24070000.video-codec/test_core sequence-after-lcd" 25
    Run-Cmd "4K DMESG #2" "dmesg 15" 10
    Run-Cmd "INTERRUPTS AFTER #2" "cat /proc/interrupts" 10

    Run-Cmd "PREP z50play4k" "sh cp /run/z50-log/z50play4k /tmp/z50play4k && chmod +x /tmp/z50play4k && ls -lh /tmp/z50play4k /run/z50-log/H264TEST/" 10
    Run-Cmd "z50play4k DECODE BENCHUHD (30 frames, no blit)" "sh /tmp/z50play4k --file /run/z50-log/H264TEST/BENCHUHD.264 --frames 30" 30
    Run-Cmd "INTERRUPTS AFTER z50play4k" "cat /proc/interrupts" 10
    Run-Cmd "DMESG AFTER z50play4k" "dmesg 20" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
