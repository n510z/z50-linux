$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-09-linux3-boot-verify.txt'
$out = New-Object System.Text.StringBuilder

function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 15) {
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

    Run-Cmd "KERNEL & UPTIME" "uname -a; cat /proc/version; uptime; cat /proc/cmdline"
    Run-Cmd "LINUX3 DEVICES & DRIVERS" "ls -la /dev/z50* 2>&1; ls -la /sys/devices/platform/*h264* /sys/devices/platform/*gevg* 2>&1"
    Run-Cmd "DMESG KEY LINES" "dmesg | grep -iE 'Linux version|PREEMPT|z50-h264|z50-gevg|mmc0|sdhci|z50: sd|brcmfmac|squashfs|lz4|dwc3|video|v4l' | tail -n 60"
    Run-Cmd "INTERRUPTS" "cat /proc/interrupts"
    Run-Cmd "SD IOS & CLKSEL" "cat /sys/kernel/debug/mmc0/ios 2>&1"
    Run-Cmd "CLKSEL PEEK" "peek 0x04281000; peek 0x04281008; peek 0x0428100c; peek 0x04281010"
    Run-Cmd "FILESYSTEMS & SD CONTENTS" "grep -E 'squashfs|ext4|exfat|overlay|vfat' /proc/filesystems; ls -la /run/z50-log/ | head -n 30"
    Run-Cmd "CPU & PROCESSES" "cat /proc/loadavg; ps | head -n 40"
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
