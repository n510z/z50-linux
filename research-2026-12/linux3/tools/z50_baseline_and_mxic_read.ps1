param(
    [string]$PortName = 'COM3',
    [string]$OutFile  = 'Z:\proshivka\linux3\runs\diag-02-baseline.txt'
)
$ErrorActionPreference = 'Stop'
$port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
$port.ReadTimeout = 200; $port.WriteTimeout = 5000

function Cmd([string]$c, [int]$t = 30) {
    $port.DiscardInBuffer()
    $port.Write("$c`n")
    $sb = [System.Text.StringBuilder]::new()
    $dl = [DateTime]::UtcNow.AddSeconds($t)
    while ([DateTime]::UtcNow -lt $dl) {
        if ($port.BytesToRead -gt 0) {
            $b = New-Object byte[] $port.BytesToRead
            $n = $port.Read($b, 0, $b.Length)
            [void]$sb.Append([Text.Encoding]::ASCII.GetString($b, 0, $n))
            if ($sb.ToString().Contains("z50> ")) { break }
        } else { Start-Sleep -Milliseconds 20 }
    }
    return $sb.ToString().Replace("`r`n", "`n").Replace("`r", "")
}

$log = [System.Text.StringBuilder]::new()
function Run([string]$label, [string]$c, [int]$t = 30) {
    $r = Cmd $c $t
    [void]$log.AppendLine("=== $label ===")
    [void]$log.AppendLine($r)
    Write-Output "=== $label ==="
    Write-Output $r
}

try {
    $port.Open(); $port.Write("`n"); Start-Sleep -Milliseconds 300; $null = $port.ReadExisting()
    Run "HELP" "help" 5
    Run "MXIC_0100" "peek 0x20010100 8" 5
    Run "MXIC_5004" "peek 0x20015004 1" 5
    Run "MXIC_5020" "peek 0x20015020 8" 5
    Run "MXIC_4800_FIRST32" "peek 0x20014800 32" 5
    Run "MXIC_0044" "peek 0x20010044 1" 5
    Run "BASELINE_4K_RUN" "sh echo sequence-after-lcd > /sys/devices/platform/24070000.video-codec/test_core; echo RC=\$?" 30
    Run "BASELINE_4K_SAMPLES" "cat /sys/devices/platform/24070000.video-codec/sequence_samples" 10
    [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [Text.UTF8Encoding]::new($false))
} finally {
    if ($port.IsOpen) { $port.Close() }
}
