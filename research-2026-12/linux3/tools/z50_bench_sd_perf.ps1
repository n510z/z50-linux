$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-10-sd-and-perf.txt'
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

    Run-Cmd "HELP" "help" 10
    Run-Cmd "LS /dev/z50*" "ls /dev" 10
    Run-Cmd "LS /run/z50-log" "ls /run/z50-log" 10
    Run-Cmd "PEEK CLKSEL 0x04281000" "peek 0x04281000" 5
    Run-Cmd "PEEK CLKSEL 0x04281008" "peek 0x04281008" 5
    Run-Cmd "PEEK CLKSEL 0x0428100c" "peek 0x0428100c" 5
    Run-Cmd "PEEK CLKSEL 0x04281010" "peek 0x04281010" 5
    Run-Cmd "PEEK SDHCI 0x2a10002c (CLKCTL)" "peek 0x2a10002c" 5
    Run-Cmd "PERF SD #1" "perf sd" 30
    Run-Cmd "PERF SD #2" "perf sd" 30
    Run-Cmd "LOADAVG & MEMINFO" "cat /proc/loadavg" 5
    Run-Cmd "MEMINFO" "cat /proc/meminfo" 5
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
