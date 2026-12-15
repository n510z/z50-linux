$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 1500
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()
try {
    Start-Sleep -Milliseconds 150
    [void]$sp.ReadExisting()
    function Run-Cmd([string]$cmd) {
        $sp.Write($cmd + "`r`n")
        $sb = New-Object System.Text.StringBuilder
        $deadline = (Get-Date).AddSeconds(6)
        while ((Get-Date) -lt $deadline) {
            Start-Sleep -Milliseconds 100
            $d = $sp.ReadExisting()
            if ($d) {
                [void]$sb.Append($d)
                if ($sb.ToString() -match 'z50>\s*$') { break }
            }
        }
        return $sb.ToString()
    }
    Write-Host "=== UNAME & CMDLINE ==="
    Write-Host (Run-Cmd "uname -a; cat /proc/cmdline")
    Write-Host "=== FILESYSTEMS ==="
    Write-Host (Run-Cmd "cat /proc/filesystems")
    Write-Host "=== MOUNTS & NET ==="
    Write-Host (Run-Cmd "cat /proc/mounts; ls /sys/class/net /sys/class/bluetooth /sys/class/input /sys/class/mmc_host 2>/dev/null")
    Write-Host "=== SD CLOCKS & MMCSD ==="
    Write-Host (Run-Cmd "cat /sys/kernel/debug/mmc0/ios 2>/dev/null; ls /sys/bus/mmc/devices/* 2>/dev/null; dmesg | grep -iE 'mmc|sdhci|z50: sd|brcmfmac|bt|hid|squash|loop|overlay|ext4' | tail -n 30")
} finally {
    $sp.Close()
}
