<#
.SYNOPSIS
    Extracts Nikon Z50 C2.60 MXIC DDR arbiter profile tables (FUN_1005a02c / DAT_c18fc4b0)
    from Z:\proshivka\emulator\firmware\extracted\z50-eg-stock.bin into kernel/z50_mxic_profiles.h.
#>
param(
    [string]$FirmwarePath = 'Z:\proshivka\emulator\firmware\extracted\z50-eg-stock.bin',
    [string]$OutHeader    = 'Z:\proshivka\linux3\kernel\z50_mxic_profiles.h'
)

$ErrorActionPreference = 'Stop'
$bytes = [System.IO.File]::ReadAllBytes($FirmwarePath)
$sha256 = (Get-FileHash -LiteralPath $FirmwarePath -Algorithm SHA256).Hash.ToLowerInvariant()

# Locate DAT_c18fc464 (19-entry saved MMIO address table starting with 0x20010038, 0x2001003c, 0x20010100)
$baseOff = -1
for ($i = 0; $i -lt $bytes.Length - 12; $i += 4) {
    if ($bytes[$i] -eq 0x38 -and $bytes[$i+1] -eq 0x00 -and $bytes[$i+2] -eq 0x01 -and $bytes[$i+3] -eq 0x20 -and
        $bytes[$i+4] -eq 0x3c -and $bytes[$i+5] -eq 0x00 -and $bytes[$i+6] -eq 0x01 -and $bytes[$i+7] -eq 0x20 -and
        $bytes[$i+8] -eq 0x00 -and $bytes[$i+9] -eq 0x01 -and $bytes[$i+10] -eq 0x01 -and $bytes[$i+11] -eq 0x20) {
        $baseOff = $i
        break
    }
}
if ($baseOff -lt 0) { throw "DAT_c18fc464 signature not found in $FirmwarePath" }

$romAddr = [int64]0x10020000L + $baseOff
$delta   = [int64]0xC18FC464L - $romAddr

function Read-U32([int]$off) {
    return [System.BitConverter]::ToUInt32($bytes, $off)
}
function Format-U32Array([uint32[]]$arr, [int]$perLine = 8) {
    $lines = [System.Collections.Generic.List[string]]::new()
    for ($i = 0; $i -lt $arr.Length; $i += $perLine) {
        $end = [Math]::Min($i + $perLine, $arr.Length) - 1
        $chunk = ($i..$end | ForEach-Object { '0x{0:x8}u' -f $arr[$_] }) -join ', '
        $lines.Add("    $chunk,")
    }
    return ($lines -join "`n")
}

# Read 8 profile descriptors at DAT_c18fc4b0 (offset +0x4c from DAT_c18fc464)
$profiles = @()
$uniqueBlobs = @{}
for ($p = 0; $p -lt 8; $p++) {
    $o = $baseOff + 0x4c + $p * 20
    $ptr = [int64](Read-U32 $o)
    $profiles += [pscustomobject]@{
        Index = $p
        Ptr   = $ptr
        R2648 = Read-U32 ($o + 4)
        R2490 = Read-U32 ($o + 8)
        R2790 = Read-U32 ($o + 12)
        R2798 = Read-U32 ($o + 16)
    }
    if (-not $uniqueBlobs.ContainsKey($ptr)) {
        $blobOff = [int](($ptr - $delta) - 0x10020000L)
        $words = New-Object uint32[] 163 # 0x28c / 4 = 163 u32 words
        for ($w = 0; $w -lt 163; $w++) {
            $words[$w] = Read-U32 ($blobOff + $w * 4)
        }
        $uniqueBlobs[$ptr] = $words
    }
}

$sb = [System.Text.StringBuilder]::new()
[void]$sb.AppendLine("/* SPDX-License-Identifier: GPL-2.0 */")
[void]$sb.AppendLine("/*")
[void]$sb.AppendLine(" * Nikon Z50 C2.60 MXIC / DDR Arbiter Profiles (FUN_1005a02c / FUN_1005a236)")
[void]$sb.AppendLine(" * Auto-extracted from z50-eg-stock.bin (SHA-256: $sha256)")
[void]$sb.AppendLine(" * ROM DAT_c18fc464 = 0x$($romAddr.ToString('X8')), RAM delta = 0x$($delta.ToString('X8'))")
[void]$sb.AppendLine(" *")
[void]$sb.AppendLine(" * Hardware layout in 0x20010000 (0x7000 aperture):")
[void]$sb.AppendLine(" *   +0x3000..+0x3058 (23w), +0x30bc..+0x30d8 (8w)  : Channel 0 QoS/priority")
[void]$sb.AppendLine(" *   +0x3100..+0x3158 (23w), +0x31bc..+0x31d8 (8w)  : Channel 1 QoS/priority")
[void]$sb.AppendLine(" *   +0x3200..+0x3258 (23w), +0x32bc..+0x32d8 (8w)  : Channel 2 QoS/priority")
[void]$sb.AppendLine(" *   +0x3300..+0x3358 (23w), +0x33bc..+0x33d8 (8w)  : Channel 3 QoS/priority")
[void]$sb.AppendLine(" *   +0x6a00..+0x6a7c (32w = 4x8w)                  : Port group masks")
[void]$sb.AppendLine(" *   +0x5010..+0x501c (4w)                          : Master enable/priority masks")
[void]$sb.AppendLine(" *   +0x2000/+0x2040/+0x2100/+0x2140 (3w x 3 each)  : Arbiter window triplets")
[void]$sb.AppendLine(" *   +0x2648, +0x2490/+0x24a0, +0x2790, +0x2798     : Per-profile rate/burst caps")
[void]$sb.AppendLine(" *   +0x0034 = 1 (commit), poll +0x0038 & 1 (ready), +0x0060 = 0")
[void]$sb.AppendLine(" */")
[void]$sb.AppendLine("#ifndef Z50_MXIC_PROFILES_H")
[void]$sb.AppendLine("#define Z50_MXIC_PROFILES_H")
[void]$sb.AppendLine("")
[void]$sb.AppendLine("#ifdef __KERNEL__")
[void]$sb.AppendLine("#include <linux/types.h>")
[void]$sb.AppendLine("#else")
[void]$sb.AppendLine("#include <stdint.h>")
[void]$sb.AppendLine("typedef uint32_t u32;")
[void]$sb.AppendLine("#endif")
[void]$sb.AppendLine("")
[void]$sb.AppendLine("#define Z50_MXIC_BASE        0x20010000u")
[void]$sb.AppendLine("#define Z50_MXIC_SIZE        0x00007000u")
[void]$sb.AppendLine("#define Z50_MXIC_BLOB_WORDS  163u")
[void]$sb.AppendLine("#define Z50_MXIC_NUM_PROFILES 8u")
[void]$sb.AppendLine("")
[void]$sb.AppendLine("struct z50_mxic_profile {")
[void]$sb.AppendLine("    const u32 *blob; /* 163 words = 0x28c bytes (FUN_1005a02c layout) */")
[void]$sb.AppendLine("    u32 reg_2648;")
[void]$sb.AppendLine("    u32 reg_2490_24a0;")
[void]$sb.AppendLine("    u32 reg_2790;")
[void]$sb.AppendLine("    u32 reg_2798;")
[void]$sb.AppendLine("};")
[void]$sb.AppendLine("")

$blobNames = @{}
$idx = 0
foreach ($ptr in ($uniqueBlobs.Keys | Sort-Object)) {
    $name = "z50_mxic_blob_$($ptr.ToString('x8'))"
    $blobNames[$ptr] = $name
    [void]$sb.AppendLine("static const u32 ${name}[Z50_MXIC_BLOB_WORDS] = {")
    [void]$sb.AppendLine((Format-U32Array $uniqueBlobs[$ptr] 8))
    [void]$sb.AppendLine("};")
    [void]$sb.AppendLine("")
    $idx++
}

[void]$sb.AppendLine("static const struct z50_mxic_profile z50_mxic_profiles[Z50_MXIC_NUM_PROFILES] = {")
foreach ($p in $profiles) {
    $bname = $blobNames[$p.Ptr]
    [void]$sb.AppendLine(("    [{0}] = {{ {1}, 0x{2:x8}u, 0x{3:x8}u, 0x{4:x8}u, 0x{5:x8}u }}," -f $p.Index, $bname, $p.R2648, $p.R2490, $p.R2790, $p.R2798))
}
[void]$sb.AppendLine("};")
[void]$sb.AppendLine("")
[void]$sb.AppendLine("#endif /* Z50_MXIC_PROFILES_H */")

$dir = Split-Path -Parent $OutHeader
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
[System.IO.File]::WriteAllText($OutHeader, $sb.ToString(), [System.Text.UTF8Encoding]::new($false))
Write-Output "Wrote $OutHeader ($($uniqueBlobs.Count) unique blobs, $($profiles.Count) profiles)"
