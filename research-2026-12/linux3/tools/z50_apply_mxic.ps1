param(
    [ValidateSet('dump-active','apply')]
    [string]$Mode = 'dump-active',
    [ValidateRange(0,7)]
    [int]$Profile = 0,
    [string]$PortName = 'COM3',
    [string]$HeaderPath = 'Z:\proshivka\linux3\kernel\z50_mxic_profiles.h',
    [string]$OutFile = 'Z:\proshivka\linux3\runs\diag-03-mxic-active.txt'
)
$ErrorActionPreference = 'Stop'

function Parse-MxicHeader([string]$path, [int]$profIdx) {
    $txt = [System.IO.File]::ReadAllText($path)
    $pm = [regex]::Match($txt, "\[$profIdx\]\s*=\s*\{\s*(\w+),\s*0x([0-9a-fA-F]+)u,\s*0x([0-9a-fA-F]+)u,\s*0x([0-9a-fA-F]+)u,\s*0x([0-9a-fA-F]+)u\s*\}")
    if (-not $pm.Success) { throw "Profile $profIdx not found in $path" }
    $blobName = $pm.Groups[1].Value
    $r2648 = [Convert]::ToUInt32($pm.Groups[2].Value, 16)
    $r2490 = [Convert]::ToUInt32($pm.Groups[3].Value, 16)
    $r2790 = [Convert]::ToUInt32($pm.Groups[4].Value, 16)
    $r2798 = [Convert]::ToUInt32($pm.Groups[5].Value, 16)

    $bm = [regex]::Match($txt, "static const u32 ${blobName}\[Z50_MXIC_BLOB_WORDS\]\s*=\s*\{([^}]+)\};")
    if (-not $bm.Success) { throw "Blob $blobName not found in $path" }
    $words = [System.Collections.Generic.List[uint32]]::new()
    foreach ($m in [regex]::Matches($bm.Groups[1].Value, '0x([0-9a-fA-F]+)u')) {
        $words.Add([Convert]::ToUInt32($m.Groups[1].Value, 16))
    }
    if ($words.Count -ne 163) { throw "Expected 163 words in $blobName, got $($words.Count)" }
    return [pscustomobject]@{
        BlobName = $blobName; Words = $words.ToArray()
        R2648 = $r2648; R2490 = $r2490; R2790 = $r2790; R2798 = $r2798
    }
}

$port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
$port.ReadTimeout = 200; $port.WriteTimeout = 5000

function Cmd([string]$c, [int]$t = 10) {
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
        } else { Start-Sleep -Milliseconds 10 }
    }
    return $sb.ToString().Replace("`r`n", "`n").Replace("`r", "").Trim()
}

function PeekWord([uint32]$addr) {
    $r = Cmd ('peek 0x{0:x8} 1' -f $addr) 5
    $m = [regex]::Match($r, '[0-9a-fA-F]{8}:\s+([0-9a-fA-F]{8})')
    if (-not $m.Success) { throw "PeekWord failed at 0x$($addr.ToString('x8')): $r" }
    return [Convert]::ToUInt32($m.Groups[1].Value, 16)
}

function Poke([uint32]$addr, [uint32]$val) {
    $c = ('poke 0x{0:x8} 0x{1:x8}' -f $addr, $val)
    $r = Cmd $c 5
    if ($r -match 'err|fail|usage') { throw "Poke failed ($c): $r" }
}

# The exact 19 shadow registers saved by FUN_1005a236 (DAT_c18fc464[0..18])
$savedAddrs = @(
    [uint32]0x20010038, [uint32]0x2001003c,
    [uint32]0x20010100, [uint32]0x20010104, [uint32]0x20010108, [uint32]0x2001010c,
    [uint32]0x20010110, [uint32]0x20010114, [uint32]0x20010118, [uint32]0x2001011c,
    [uint32]0x20015004,
    [uint32]0x20015020, [uint32]0x20015024, [uint32]0x20015028, [uint32]0x2001502c,
    [uint32]0x20015030, [uint32]0x20015034, [uint32]0x20015038, [uint32]0x2001503c
)

try {
    $port.Open(); $port.Write("`n"); Start-Sleep -Milliseconds 250; $null = $port.ReadExisting()

    if ($Mode -eq 'dump-active') {
        $sb = [System.Text.StringBuilder]::new()
        function Log([string]$title, [string]$val) {
            [void]$sb.AppendLine("=== $title ===")
            [void]$sb.AppendLine($val)
            Write-Output "=== $title ==="
            Write-Output $val
        }
        # Switch TRVSW (0x20010044) = 1 to read ACTIVE (currently running) MXIC bank!
        Poke 0x20010044 1
        try {
            Log "ACTIVE_0030_0048" (Cmd "peek 0x20010030 7" 5)
            Log "ACTIVE_TACPT_0100" (Cmd "peek 0x20010100 8" 5)
            Log "ACTIVE_5000_5040" (Cmd "peek 0x20015000 16" 5)
            Log "ACTIVE_TMARLP_3000" (Cmd "peek 0x20013000 24" 5)
            Log "ACTIVE_TMARLP_30BC" (Cmd "peek 0x200130bc 8" 5)
            Log "ACTIVE_TMARLP_3100" (Cmd "peek 0x20013100 8" 5)
            Log "ACTIVE_TLVL_2000" (Cmd "peek 0x20012000 8" 5)
            Log "ACTIVE_CAPS_2490" (Cmd "peek 0x20012490 6" 5)
            Log "ACTIVE_CAPS_2790" (Cmd "peek 0x20012790 4" 5)
            Log "ACTIVE_6A00" (Cmd "peek 0x20016a00 8" 5)
            Log "ACTIVE_4800_FIRST16" (Cmd "peek 0x20014800 16" 5)
        } finally {
            Poke 0x20010044 0
        }
        [System.IO.File]::WriteAllText($OutFile, $sb.ToString(), [Text.UTF8Encoding]::new($false))
        Write-Output "SAVED TO $OutFile"
        return
    }

    # SAFE APPLY MODE:
    # Step 0: Switch TRVSW=1, save all 19 ACTIVE shadow regs (especially TACPTCW/R and TGACPTCW/R!),
    # then switch TRVSW=0 so writes stage into shadow bank without zeroing acceptance counts!
    Poke 0x20010044 1
    $savedVals = New-Object uint32[] $savedAddrs.Length
    for ($i = 0; $i -lt $savedAddrs.Length; $i++) {
        $savedVals[$i] = PeekWord $savedAddrs[$i]
    }
    Poke 0x20010044 0

    Write-Output ("Saved active TACPTCW[0]=0x{0:x8}, TACPTCR[0]=0x{1:x8}, TGACPTCW[0]=0x{2:x8}" -f $savedVals[2], $savedVals[6], $savedVals[11])
    if ($savedVals[2] -eq 0 -and $savedVals[6] -eq 0) {
        throw "ABORT: Active TACPTCW/R read as 0! Refusing to trigger TCFTRG (0x20010034=1) to prevent DDR stall."
    }

    $p = Parse-MxicHeader $HeaderPath $Profile
    $w = $p.Words
    Write-Output "Safely applying MXIC Profile $Profile ($($p.BlobName))..."

    # 1. TMARLP (0x20013000..33DC) + 0x20016a00..7c (156 words)
    $idx = 0
    for ($ch = 0; $ch -lt 4; $ch++) {
        $base = [uint32](0x20013000 + $ch * 0x100)
        for ($i = 0; $i -lt 23; $i++) { Poke ($base + [uint32]($i * 4)) $w[$idx]; $idx++ }
        for ($i = 0; $i -lt 8;  $i++) { Poke ($base + 0xbc + [uint32]($i * 4)) $w[$idx]; $idx++ }
    }
    for ($i = 0; $i -lt 32; $i++) { Poke ([uint32](0x20016a00 + $i * 4)) $w[$idx]; $idx++ }

    # 2. Restore the 19 saved ACTIVE values into the shadow bank (exact FUN_1005a02c lines 108-113)
    for ($i = 0; $i -lt $savedAddrs.Length; $i++) {
        Poke $savedAddrs[$i] $savedVals[$i]
    }

    # 3. Write TPORTMW/R (0x20015010..1c)
    for ($i = 0; $i -lt 4; $i++) { Poke ([uint32](0x20015010 + $i * 4)) $w[$idx]; $idx++ }

    # 4. Commit shadow bank via TCFTRG = 1
    Poke 0x20010034 1
    Start-Sleep -Milliseconds 50
    Write-Output ("POST-COMMIT 0x20010038: " + (Cmd "peek 0x20010038 1" 5))
    Poke 0x20010060 0

    # 5. Arbiter window triplets (TLVL)
    $t0 = $w[160]; $t1 = $w[161]; $t2 = $w[162]
    foreach ($winBase in @([uint32]0x20012000, [uint32]0x20012040, [uint32]0x20012100, [uint32]0x20012140)) {
        for ($r = 0; $r -lt 3; $r++) {
            $b = $winBase + [uint32]($r * 12)
            Poke ($b + 0) $t0; Poke ($b + 4) $t1; Poke ($b + 8) $t2
        }
    }

    # 6. Per-profile rate/burst caps
    Poke 0x20012648 $p.R2648
    Poke 0x20012490 $p.R2490
    Poke 0x200124a0 $p.R2490
    Poke 0x20012790 $p.R2790
    Poke 0x20012798 $p.R2798
    Write-Output "MXIC PROFILE $Profile APPLIED SAFELY!"
} finally {
    if ($port.IsOpen) { $port.Close() }
}
