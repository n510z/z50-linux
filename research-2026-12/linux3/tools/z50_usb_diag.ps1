param(
    [string]$PortName = 'COM3',
    [string]$OutFile  = 'Z:\proshivka\linux3\runs\diag-01-readonly.txt'
)

$ErrorActionPreference = 'Stop'

$dir = Split-Path -Parent $OutFile
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }

$port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
$port.ReadTimeout  = 200
$port.WriteTimeout = 5000
$port.NewLine      = "`n"

function Invoke-Z50Cmd([string]$cmd, [int]$timeoutSec = 10) {
    $port.DiscardInBuffer()
    $port.Write("$cmd`n")
    $sb = [System.Text.StringBuilder]::new()
    $deadline = [DateTime]::UtcNow.AddSeconds($timeoutSec)
    while ([DateTime]::UtcNow -lt $deadline) {
        try {
            $avail = $port.BytesToRead
            if ($avail -gt 0) {
                $buf = New-Object byte[] $avail
                $n = $port.Read($buf, 0, $avail)
                [void]$sb.Append([System.Text.Encoding]::ASCII.GetString($buf, 0, $n))
                $txt = $sb.ToString().Replace("`r`n", "`n").Replace("`r", "")
                if ($txt.Contains("z50> ")) {
                    $lines = $txt -split "`n"
                    if ($lines.Length -gt 0 -and $lines[0].Trim() -eq $cmd) {
                        $lines = $lines[1..($lines.Length - 1)]
                    }
                    while ($lines.Length -gt 0 -and $lines[$lines.Length - 1].Trim().EndsWith("z50>")) {
                        $last = $lines[$lines.Length - 1].Trim()
                        $last = $last.Substring(0, $last.Length - 4).Trim()
                        if ($last -eq '') {
                            if ($lines.Length -eq 1) { $lines = @() } else { $lines = $lines[0..($lines.Length - 2)] }
                        } else {
                            $lines[$lines.Length - 1] = $last
                            break
                        }
                    }
                    return ($lines -join "`n")
                }
            } else {
                Start-Sleep -Milliseconds 20
            }
        } catch [System.TimeoutException] {
        }
    }
    return "TIMEOUT: " + $sb.ToString()
}

$log = [System.Text.StringBuilder]::new()
function Log-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 10) {
    $out = Invoke-Z50Cmd $cmd $timeoutSec
    [void]$log.AppendLine("=== $label ($cmd) ===")
    [void]$log.AppendLine($out)
    [void]$log.AppendLine("")
    Write-Output "=== $label ==="
    Write-Output $out
}

try {
    $port.Open()
    Start-Sleep -Milliseconds 200
    $port.Write("`n")
    Start-Sleep -Milliseconds 400
    $null = $port.ReadExisting()

    Log-Cmd "BOOT_ID" "cat /proc/sys/kernel/random/boot_id"
    Log-Cmd "UNAME" "sh uname -a"
    Log-Cmd "UPTIME" "cat /proc/uptime"
    Log-Cmd "RAMFIX_PARAM" "cat /sys/module/z50_stages/parameters/ramfix"
    Log-Cmd "H264_SYSFS" "sh ls -la /sys/bus/platform/devices/24070000.video-codec"
    Log-Cmd "PD1_AND_426A000" "peek 0x0428700c 1"
    Log-Cmd "STATUS_426A000" "peek 0x0426a000 1"
    Log-Cmd "CLK_04280074_88" "peek 0x04280074 6"
    Log-Cmd "RAMPD_04281020_5C" "peek 0x04281020 16"

    # Safe read-only MXIC DDR Crossbar probe (always clocked since CPU runs on LPDDR3)
    Log-Cmd "MXIC_0030_0040" "peek 0x20010030 6"
    Log-Cmd "MXIC_0060" "peek 0x20010060 2"
    Log-Cmd "MXIC_CH0_3000" "peek 0x20013000 24"
    Log-Cmd "MXIC_CH0_30BC" "peek 0x200130bc 8"
    Log-Cmd "MXIC_CH1_3100" "peek 0x20013100 8"
    Log-Cmd "MXIC_5010_MASKS" "peek 0x20015010 4"
    Log-Cmd "MXIC_2000_WIN" "peek 0x20012000 4"
    Log-Cmd "MXIC_2040_WIN" "peek 0x20012040 4"
    Log-Cmd "MXIC_2490_CAPS" "peek 0x20012490 6"
    Log-Cmd "MXIC_2648_CAP" "peek 0x20012648 2"
    Log-Cmd "MXIC_2790_CAPS" "peek 0x20012790 4"
    Log-Cmd "MXIC_6A00_PORTGRP" "peek 0x20016a00 8"
    Log-Cmd "TOP_IDLE" "sh top -bn1 | head -n 15"
    Log-Cmd "H264TEST_DIR" "sh ls -la /run/z50-log/H264TEST"

    [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [System.Text.UTF8Encoding]::new($false))
    Write-Output "SAVED TO $OutFile"
} finally {
    if ($port.IsOpen) { $port.Close() }
}
