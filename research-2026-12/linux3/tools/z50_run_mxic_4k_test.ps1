param(
    [string]$PortName = 'COM3',
    [string]$PyScript = 'Z:\proshivka\linux3\tools\mxic_apply_on_cam.py',
    [string]$OutFile  = 'Z:\proshivka\linux3\runs\diag-04-mxic-p0-4k.txt'
)
$ErrorActionPreference = 'Stop'

$b64 = [Convert]::ToBase64String([System.IO.File]::ReadAllBytes($PyScript))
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
    $port.Open(); $port.Write("`n"); Start-Sleep -Milliseconds 300; $null = $port.ReadExisting()
    Run "BOOT_ID" "cat /proc/sys/kernel/random/boot_id" 5

    # Upload Python script in safe 512-char base64 chunks into chroot /tmp
    $null = Cmd "sh mkdir -p /run/z50-x/root/tmp && rm -f /run/z50-x/root/tmp/mxic_apply.b64 /run/z50-x/root/tmp/mxic_apply.py" 5
    for ($i = 0; $i -lt $b64.Length; $i += 512) {
        $chunk = $b64.Substring($i, [Math]::Min(512, $b64.Length - $i))
        $null = Cmd "sh printf '%s' '$chunk' >> /run/z50-x/root/tmp/mxic_apply.b64" 5
    }
    Run "DECODE_PY" "sh base64 -d /run/z50-x/root/tmp/mxic_apply.b64 > /run/z50-x/root/tmp/mxic_apply.py && cp -a /dev/mem /run/z50-x/root/tmp/devmem && wc -c /run/z50-x/root/tmp/mxic_apply.py" 5
    Run "MXIC_DRY" "sh chroot /run/z50-x/root /usr/bin/python3 /tmp/mxic_apply.py --dry" 10
    $applyOut = Run "MXIC_APPLY_P0" "sh chroot /run/z50-x/root /usr/bin/python3 /tmp/mxic_apply.py" 15
    $null = Cmd "sh rm -f /run/z50-x/root/tmp/devmem" 5
    if ($applyOut -notmatch 'COMMIT OK!') {
        Write-Output "STOPPING: MXIC apply did not print COMMIT OK!"
        [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [Text.UTF8Encoding]::new($false))
        return
    }
    Run "H264_4K_AFTER_MXIC_P0" "sh echo sequence-after-lcd > /sys/devices/platform/24070000.video-codec/test_core; echo RC=`$?" 30
    Run "H264_4K_SAMPLES" "cat /sys/devices/platform/24070000.video-codec/sequence_samples" 10
    Run "DMESG_TAIL" "dmesg 25" 10
    [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [Text.UTF8Encoding]::new($false))
    Write-Output "SAVED TO $OutFile"
} finally {
    if ($port.IsOpen) { $port.Close() }
}
