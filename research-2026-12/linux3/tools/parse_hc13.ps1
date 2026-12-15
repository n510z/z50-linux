<#
.SYNOPSIS
    Parses A:\HC1300.BIN (HC14 format) captured by Z:\proshivka\linux3\nka\SNAKE.NKA
    and dumps all idle vs active stock 4K clocks, PLLs, RAM_PD, MXIC, and verified H.264 codec registers.
#>
param(
    [Parameter(Mandatory=$true)][string]$BinPath,
    [string]$OutTxt = ''
)
$ErrorActionPreference = 'Stop'
$b = [System.IO.File]::ReadAllBytes($BinPath)
$pos = 0
function RdU32 { $v = [BitConverter]::ToUInt32($b, $script:pos); $script:pos += 4; return $v }
function RdArr([int]$n) { $a = New-Object uint32[] $n; for ($i=0; $i -lt $n; $i++) { $a[$i] = RdU32 }; return $a }
function RdSys {
    return [pscustomobject]@{
        valid = RdU32; ms = RdU32
        clk_04280000 = RdArr 36; res_04281000 = RdArr 28; pll_04264000 = RdArr 24
        status_0426a000 = RdU32; pmu_04287000 = RdArr 12
        mxic_0000 = RdArr 26; mxic_0100 = RdArr 8; mxic_2000 = RdArr 10
        mxic_2490 = RdArr 6; mxic_2648 = RdArr 2; mxic_2790 = RdArr 4
        mxic_3000 = RdArr 24; mxic_30bc = RdArr 8; mxic_5000 = RdArr 16; mxic_6a00 = RdArr 8
    }
}

$codecOffs = @(
    0x400, 0x404, 0x438, 0x43c, 0x440, 0x454, 0x464,
    0x490, 0x494, 0x498, 0x49c, 0x4a0, 0x4a4, 0x4b8,
    0x4d4, 0x4f0, 0x4fc,
    0xa40, 0xa44, 0xa48, 0xa4c, 0xa50, 0xa54, 0xa58, 0xa5c,
    0xa60, 0xa64, 0xa68, 0xa6c, 0xa70, 0xa74, 0xa78, 0xa7c,
    0xc00, 0xc20, 0xc24,
    0xc40, 0xc44, 0xc48, 0xc4c, 0xc50, 0xc54, 0xc58, 0xc5c,
    0xc60, 0xc64, 0xc68, 0xc6c, 0xc70, 0xc74, 0xc78, 0xc7c,
    0xce0,
    0xd00, 0xd08, 0xd1c, 0xddc,
    0xf14, 0xf18, 0xf1c, 0x000
)

$magic = RdU32; $ver = RdU32; $total = RdU32; $fcnt = RdU32; $done = RdU32; $diag = RdU32
if ($magic -ne 0x33314348) { throw ("Bad magic 0x{0:x8} (expected HC13)" -f $magic) }
$idle   = RdSys
$active = RdSys
$codec  = [pscustomobject]@{
    valid = RdU32; ms = RdU32; count = RdU32; vals = RdArr 61
}
$frames = @()
for ($i=0; $i -lt 32; $i++) {
    $frames += [pscustomobject]@{
        ms = RdU32; sz = RdU32; y = RdU32; c = RdU32; pix0 = RdU32; dom = RdU32; clk80 = RdU32
    }
}

$sb = [System.Text.StringBuilder]::new()
function P([string]$s) { [void]$sb.AppendLine($s); Write-Output $s }
function DumpNZ([string]$title, [uint32]$base, [uint32[]]$arr) {
    P "=== $title ==="
    for ($i=0; $i -lt $arr.Length; $i++) {
        if ($arr[$i] -ne 0) {
            P ("  0x{0:x8}: 0x{1:x8}" -f ($base + [uint32]($i*4)), $arr[$i])
        }
    }
}
function DumpDiff([string]$title, [uint32]$base, [uint32[]]$a, [uint32[]]$c) {
    $diffs = @()
    for ($i=0; $i -lt $a.Length; $i++) {
        if ($a[$i] -ne $c[$i]) {
            $diffs += ("  0x{0:x8}: idle=0x{1:x8} -> active=0x{2:x8}" -f ($base + [uint32]($i*4)), $a[$i], $c[$i])
        }
    }
    if ($diffs.Count -gt 0) {
        P "=== DIFF $title (idle -> active) ==="
        foreach ($d in $diffs) { P $d }
    }
}

P ("HC14 v{0} total={1} bytes={2} done={3} diag=0x{4:x} frames={5} idle_v={6} active_v={7} codec_v={8}" -f $ver, $total, $b.Length, $done, $diag, $fcnt, $idle.valid, $active.valid, $codec.valid)
P ("0x0426a000: idle=0x{0:x8} active=0x{1:x8}" -f $idle.status_0426a000, $active.status_0426a000)

P "=== FRAMES (first 12) ==="
for ($i=0; $i -lt [Math]::Min([int]$fcnt, 12); $i++) {
    $f = $frames[$i]
    P ("  [{0:D2}] ms={1} sz={2} y=0x{3:x8} pix0=0x{4:x8} dom=0x{5:x2} clk80=0x{6:x8}" -f $i, $f.ms, $f.sz, $f.y, $f.pix0, $f.dom, $f.clk80)
}

if ($active.valid -ne 0) {
    DumpDiff "CLK 0x04280000" 0x04280000 $idle.clk_04280000 $active.clk_04280000
    DumpDiff "RES 0x04281000" 0x04281000 $idle.res_04281000 $active.res_04281000
    DumpDiff "PLL 0x04264000" 0x04264000 $idle.pll_04264000 $active.pll_04264000
    DumpDiff "PMU 0x04287000" 0x04287000 $idle.pmu_04287000 $active.pmu_04287000
    DumpDiff "MXIC 0x20013000" 0x20013000 $idle.mxic_3000 $active.mxic_3000
    DumpDiff "MXIC 0x20015000" 0x20015000 $idle.mxic_5000 $active.mxic_5000
    DumpDiff "MXIC 0x20012000" 0x20012000 $idle.mxic_2000 $active.mxic_2000
    DumpDiff "MXIC 0x20012490" 0x20012490 $idle.mxic_2490 $active.mxic_2490
    DumpDiff "MXIC 0x20012790" 0x20012790 $idle.mxic_2790 $active.mxic_2790
    DumpNZ "ACTIVE MXIC 0x20010000" 0x20010000 $active.mxic_0000
    DumpNZ "ACTIVE MXIC 0x20010100" 0x20010100 $active.mxic_0100
    DumpNZ "ACTIVE MXIC 0x20012000" 0x20012000 $active.mxic_2000
    DumpNZ "ACTIVE MXIC 0x20012490" 0x20012490 $active.mxic_2490
    DumpNZ "ACTIVE MXIC 0x20012790" 0x20012790 $active.mxic_2790
    DumpNZ "ACTIVE MXIC 0x20013000" 0x20013000 $active.mxic_3000
    DumpNZ "ACTIVE MXIC 0x20015000" 0x20015000 $active.mxic_5000
    DumpNZ "ACTIVE MXIC 0x20016a00" 0x20016a00 $active.mxic_6a00
} else {
    DumpNZ "IDLE MXIC 0x20010000" 0x20010000 $idle.mxic_0000
    DumpNZ "IDLE MXIC 0x20012000" 0x20012000 $idle.mxic_2000
    DumpNZ "IDLE MXIC 0x20013000" 0x20013000 $idle.mxic_3000
    DumpNZ "IDLE MXIC 0x20015000" 0x20015000 $idle.mxic_5000
}

if ($codec.valid -ne 0) {
    P "=== ACTIVE H264 VERIFIED REGS (0x24070000) ==="
    for ($i=0; $i -lt $codec.count; $i++) {
        $off = $codecOffs[$i]
        P ("  0x2407{0:x4}: 0x{1:x8}" -f $off, $codec.vals[$i])
    }
}

if ($OutTxt) {
    [System.IO.File]::WriteAllText($OutTxt, $sb.ToString(), [Text.UTF8Encoding]::new($false))
    Write-Output "SAVED REPORT TO $OutTxt"
}
