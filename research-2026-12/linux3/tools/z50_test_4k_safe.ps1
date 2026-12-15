param(
    [string]$PortName = 'COM3',
    [string]$OutFile  = 'Z:\proshivka\linux3\runs\diag-05-4k-safe-exp.txt'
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

    Run "BEFORE_REGS" "peek 0x04264020 1" 5
    Run "BEFORE_426A000" "peek 0x0426a000 1" 5
    Run "BEFORE_RAMPD" "peek 0x04281058 2" 5

    # Step 1: Safe stock EG value for 0x04264020 (verified no-hang in r18)
    Run "SET_04264020" "poke 0x04264020 0x153b0803" 5
    Run "AFTER_04264020_426A" "peek 0x0426a000 1" 5

    # Step 2: Clear RAM_PD 0x04281058 bits 19, 22, 23, 24, 30 ONE BY ONE (keep bit 29=0x20000000, NEVER touch 0x0428105C!)
    foreach ($step in @(
        @("CLR_BIT19", "0x61c00000"),
        @("CLR_BIT22", "0x61800000"),
        @("CLR_BIT23", "0x61000000"),
        @("CLR_BIT24", "0x60000000"),
        @("CLR_BIT30", "0x20000000")
    )) {
        Run ("RAMPD_" + $step[0]) ("poke 0x04281058 " + $step[1]) 5
        Run ("426A_AFTER_" + $step[0]) "peek 0x0426a000 1" 5
    }

    # Step 3: Safe MXIC TLVL triplets ONLY (no TCFTRG! instant effect per im_mxic.c:5154)
    foreach ($wb in @([uint32]0x20012000, [uint32]0x20012040, [uint32]0x20012100, [uint32]0x20012140)) {
        for ($r = 0; $r -lt 3; $r++) {
            $b = $wb + [uint32]($r * 12)
            $null = Cmd ('poke 0x{0:x8} 0x18080000' -f ($b + 0)) 5
            $null = Cmd ('poke 0x{0:x8} 0x00100800' -f ($b + 4)) 5
            $null = Cmd ('poke 0x{0:x8} 0x00080800' -f ($b + 8)) 5
        }
    }
    Run "TLVL_VERIFY" "peek 0x20012000 6" 5

    # Step 4: Run 4K decode test on fresh boot!
    Run "H264_4K_RUN" "sh echo sequence-after-lcd > /sys/devices/platform/24070000.video-codec/test_core; echo RC=`$?" 30
    Run "H264_4K_SAMPLES" "cat /sys/devices/platform/24070000.video-codec/sequence_samples" 10
    Run "DMESG_H264" "dmesg 20" 10

    # Step 5: Check why browser.py burns 27-35% CPU at idle!
    Run "BROWSER_CPU_CHECK" "sh ps -o pid,pcpu,stat,args | grep -E 'browser|exmcu|init|jwm' || true" 5
    Run "BROWSER_PY_HEAD" "sh head -n 60 /run/z50-x/root/opt/z50/browser.py 2>&1 || true" 5

    [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [Text.UTF8Encoding]::new($false))
    Write-Output "SAVED TO $OutFile"
} finally {
    if ($port.IsOpen) { $port.Close() }
}
