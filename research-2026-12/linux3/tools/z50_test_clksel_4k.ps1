param(
    [string]$PortName = 'COM3',
    [string]$OutFile  = 'Z:\proshivka\linux3\runs\diag-08-clksel-4k.txt'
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
        } else { Start-Sleep -Milliseconds 15 }
    }
    return $sb.ToString().Replace("`r`n", "`n").Replace("`r", "").Trim()
}

$log = [System.Text.StringBuilder]::new()
function Run([string]$label, [string]$c, [int]$t = 30) {
    $r = Cmd $c $t
    [void]$log.AppendLine("=== $label ===")
    [void]$log.AppendLine($r)
    Write-Output "=== $label ==="
    Write-Output $r
    return $r
}

try {
    $port.Open(); $port.Write("`n"); Start-Sleep -Milliseconds 250; $null = $port.ReadExisting()

    Run "BOOT_ID" "cat /proc/sys/kernel/random/boot_id" 5
    Run "CLKSEL_BEFORE" "peek 0x04281000 6" 5

    # Apply stock CLKSEL values via self-clearing write-enable masks (DAT_1062b098)
    Run "SET_1000" "poke 0x04281000 0x00500800" 5
    Run "SET_1008" "poke 0x04281008 0x00300000" 5
    Run "SET_1010" "poke 0x04281010 0xba000000" 5
    Start-Sleep -Milliseconds 100
    Run "CLKSEL_AFTER" "peek 0x04281000 6" 5

    # Benchmark 4K decode!
    Run "H264_4K_RUN" "sh echo sequence-after-lcd > /sys/devices/platform/24070000.video-codec/test_core; echo RC=`$?" 30
    Run "H264_4K_SAMPLES" "cat /sys/devices/platform/24070000.video-codec/sequence_samples" 10
    Run "DMESG_H264" "dmesg 20" 10

    [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [Text.UTF8Encoding]::new($false))
    Write-Output "SAVED TO $OutFile"
} finally {
    if ($port.IsOpen) { $port.Close() }
}
