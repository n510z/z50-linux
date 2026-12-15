$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-18-sd-clksel-and-pids.txt'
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
    $sp.Write("`r`n"); Start-Sleep -Milliseconds 250; [void]$sp.ReadExisting()

    Run-Cmd "IDENTIFY TOP PIDS" "user python3 -c `"import os; [print(p, open(f'/proc/{p}/cmdline','rb').read().replace(b'\0',b' ')) for p in [1,88,89,200,269,270,272,287] if os.path.exists(f'/proc/{p}/cmdline')]`"" 10
    Run-Cmd "0x0428100c BEFORE" "peek 0x0428100c" 5
    Run-Cmd "SET 0x0428100c <- 0x00110000 (50 MHz HS)" "poke 0x0428100c 0x00110000" 5
    Run-Cmd "0x0428100c AFTER 0x00110000" "peek 0x0428100c" 5
    Run-Cmd "PERF SD @ 0x00110000 (#1)" "perf sd" 25
    Run-Cmd "PERF SD @ 0x00110000 (#2)" "perf sd" 25
    Run-Cmd "DMESG TAIL" "dmesg 10" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
