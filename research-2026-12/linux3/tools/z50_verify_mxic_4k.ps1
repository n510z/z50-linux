param(
    [string]$PortName = 'COM3',
    [string]$OutFile  = 'Z:\proshivka\linux3\runs\diag-06-mxic-p0-boot-4k.txt'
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
    Run "UPTIME" "cat /proc/uptime" 5
    # Pure read-only verification of MXIC Profile 0 (TRVSW is already 1!)
    Run "MXIC_0038_0048" "peek 0x20010038 5" 5
    Run "MXIC_5010_5028" "peek 0x20015010 6" 5
    Run "MXIC_2000_2010" "peek 0x20012000 4" 5
    Run "MXIC_3000_3020" "peek 0x20013000 8" 5
    Run "MXIC_6A00_6A14" "peek 0x20016a00 6" 5
    Run "RES_04281060"   "peek 0x04281060 4" 5

    # Run 4K H.264 decode benchmark!
    Run "H264_4K_RUN" "sh echo sequence-after-lcd > /sys/devices/platform/24070000.video-codec/test_core; echo RC=`$?" 30
    Run "H264_4K_SAMPLES" "cat /sys/devices/platform/24070000.video-codec/sequence_samples" 10
    Run "DMESG_H264" "dmesg 25" 10

    [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [Text.UTF8Encoding]::new($false))
    Write-Output "SAVED TO $OutFile"
} finally {
    if ($port.IsOpen) { $port.Close() }
}
