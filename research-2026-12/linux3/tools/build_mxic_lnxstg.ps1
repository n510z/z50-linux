<#
.SYNOPSIS
    Builds patched LNXSTG.BIN + SAPP.BIN in Z:\proshivka\linux3\boot\ with
    early-boot SRAM MXIC Profile 0 + 4K CLKSEL (0x04281000/08/10 -> 41.31 fps)
    appended cleanly to any LNXSTG_BASE.BIN + SAPP_BASE.BIN.
#>
param(
    [string]$BaseLnxstg = 'Z:\proshivka\linux3\boot\LNXSTG_BASE.BIN',
    [string]$BaseSapp   = 'Z:\proshivka\linux3\boot\SAPP_BASE.BIN',
    [string]$HookSource = 'Z:\proshivka\linux3\boot\mxic_stage2_hook.c',
    [string]$OutDir     = 'Z:\proshivka\linux3\boot'
)
$ErrorActionPreference = 'Stop'

$binDir  = 'Z:\proshivka\firewere\.toolchain\xpack-arm-none-eabi-gcc-15.2.1-1.1\bin'
$gcc     = Join-Path $binDir 'arm-none-eabi-gcc.exe'
$objcopy = Join-Path $binDir 'arm-none-eabi-objcopy.exe'
$objdump = Join-Path $binDir 'arm-none-eabi-objdump.exe'

$lnx  = [System.IO.File]::ReadAllBytes($BaseLnxstg)
$sapp = [System.IO.File]::ReadAllBytes($BaseSapp)
if ($lnx.Length -lt 7000 -or $lnx.Length -gt 10800 -or $sapp.Length -lt 400 -or $sapp.Length -gt 512) {
    throw "Unexpected base sizes: LNXSTG=$($lnx.Length) SAPP=$($sapp.Length)"
}

$stageBase = [uint32]0x7f104000

# Auto-locate `movs r1, #0xdb` (0x21db -> db 21) followed by Thumb-2 BL to checkpoint
$blOff = -1
for ($i = 0x1000; $i -lt [Math]::Min($lnx.Length - 6, 0x1800); $i += 2) {
    if ($lnx[$i] -eq 0xdb -and $lnx[$i + 1] -eq 0x21) {
        $hw1 = [BitConverter]::ToUInt16($lnx, $i + 2)
        $hw2 = [BitConverter]::ToUInt16($lnx, $i + 4)
        if (($hw1 -band 0xf800) -eq 0xf000 -and ($hw2 -band 0xd000) -eq 0xd000) {
            $blOff = $i + 2
            break
        }
    }
}
if ($blOff -lt 0) { throw "Could not find movs r1,#0xdb; bl checkpoint in $BaseLnxstg" }

# Decode existing Thumb-2 BL target -> checkpoint address
function Decode-Thumb2BL([uint16]$hw1, [uint16]$hw2) {
    $s   = ($hw1 -shr 10) -band 1
    $i10 = $hw1 -band 0x3ff
    $j1  = ($hw2 -shr 13) -band 1
    $j2  = ($hw2 -shr 11) -band 1
    $i11 = $hw2 -band 0x7ff
    $i1  = ($j1 -bxor $s) -bxor 1
    $i2  = ($j2 -bxor $s) -bxor 1
    $off = ($s -shl 24) -bor ($i1 -shl 23) -bor ($i2 -shl 22) -bor ($i10 -shl 12) -bor ($i11 -shl 1)
    if ($s -ne 0) { $off = $off -bor (-1 -shl 25) }
    return [int]$off
}

$origDelta = Decode-Thumb2BL ([BitConverter]::ToUInt16($lnx, $blOff)) ([BitConverter]::ToUInt16($lnx, $blOff + 2))
$ckptAddr  = [uint32]($stageBase + $blOff + 4 + $origDelta)
$ckptThumb = [uint32]($ckptAddr -bor 1)
Write-Host ("Found 0xdb BL @ +0x{0:x4} -> checkpoint=0x{1:x8} (Thumb 0x{2:x8})" -f $blOff, $ckptAddr, $ckptThumb)

# Compute base sum32 and auto-locate movw r6 (byte len), movw r5 (word len), and sum32 in SAPP_BASE
[uint64]$baseSum = 0
for ($i = 0; $i -lt $lnx.Length; $i += 4) {
    $baseSum = ($baseSum + [uint64][BitConverter]::ToUInt32($lnx, $i)) -band [uint64]0xffffffffL
}
$baseSum32 = [uint32]$baseSum
$baseWords = [uint32]($lnx.Length / 4)

function Encode-Thumb2Movw([int]$rd, [int]$imm16) {
    $imm4 = ($imm16 -shr 12) -band 0xf
    $iBit = ($imm16 -shr 11) -band 1
    $imm3 = ($imm16 -shr 8)  -band 7
    $imm8 = $imm16 -band 0xff
    $hw1 = [uint16](0xf240 -bor ($iBit -shl 10) -bor $imm4)
    $hw2 = [uint16](($imm3 -shl 12) -bor ($rd -shl 8) -bor $imm8)
    return @($hw1, $hw2)
}

function Find-Movw([byte[]]$buf, [int]$rd, [int]$imm16) {
    $want = Encode-Thumb2Movw $rd $imm16
    for ($i = 0; $i -lt $buf.Length - 4; $i += 2) {
        if ([BitConverter]::ToUInt16($buf, $i) -eq $want[0] -and [BitConverter]::ToUInt16($buf, $i + 2) -eq $want[1]) {
            return $i
        }
    }
    return -1
}

$offMovwR6 = Find-Movw $sapp 6 $lnx.Length
$offMovwR5 = Find-Movw $sapp 5 ([int]$baseWords)
$offSum32  = -1
for ($i = 0; $i -lt $sapp.Length - 4; $i += 4) {
    if ([BitConverter]::ToUInt32($sapp, $i) -eq $baseSum32) { $offSum32 = $i; break }
}
if ($offMovwR6 -lt 0 -or $offMovwR5 -lt 0 -or $offSum32 -lt 0) {
    throw "Failed to locate SAPP offsets: r6=$offMovwR6 r5=$offMovwR5 sum32=$offSum32"
}
Write-Host ("Found SAPP_BASE offsets: movw_r6=+0x{0:x4} movw_r5=+0x{1:x4} sum32=+0x{2:x4}" -f $offMovwR6, $offMovwR5, $offSum32)

$hookAddr = $stageBase + [uint32]$lnx.Length

$ld = @"
SECTIONS {
  . = 0x$($hookAddr.ToString('x8'));
  .text : { *(.text.entry) *(.text*) *(.rodata*) }
  .data : { *(.data*) }
  . = ALIGN(4);
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.ARM.attributes) *(.note*) *(.bss*) }
}
"@

$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("z50mxic_" + [Guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $tmp -Force | Out-Null
try {
    $ldPath  = Join-Path $tmp 'hook.ld'
    $elfPath = Join-Path $tmp 'hook.elf'
    $binPath = Join-Path $tmp 'hook.bin'
    [System.IO.File]::WriteAllText($ldPath, $ld, [System.Text.Encoding]::ASCII)

    $defCkpt = "-DZ50_CHECKPOINT_THUMB=0x$($ckptThumb.ToString('x8'))u"
    $out = & $gcc -mcpu=cortex-a7 -mthumb -mfloat-abi=soft -Os -ffreestanding -fno-builtin -nostdlib `
        -fno-pic -fno-common -ffixed-r7 -ffunction-sections -fdata-sections -Wall -Wextra -Werror `
        $defCkpt -T $ldPath '-Wl,--gc-sections' '-Wl,-e,mxic_boot_trampoline' -o $elfPath $HookSource 2>&1
    if ($LASTEXITCODE -ne 0) { throw "gcc failed:`n$($out -join "`n")" }

    & $objcopy -O binary $elfPath $binPath
    if ($LASTEXITCODE -ne 0) { throw "objcopy failed" }

    $hookBytes = [System.IO.File]::ReadAllBytes($binPath)
    $pad = (4 - ($hookBytes.Length % 4)) % 4
    $newLen = $lnx.Length + $hookBytes.Length + $pad
    if ($newLen -ge 0x3000) { throw "Patched LNXSTG.BIN ($newLen bytes) would overlap 0x7f107000 SRAM TDM buffer!" }

    $newLnx = New-Object byte[] $newLen
    [Array]::Copy($lnx, 0, $newLnx, 0, $lnx.Length)
    [Array]::Copy($hookBytes, 0, $newLnx, $lnx.Length, $hookBytes.Length)

    function Encode-Thumb2BL([int]$delta) {
        $s   = ($delta -shr 24) -band 1
        $i1  = ($delta -shr 23) -band 1
        $i2  = ($delta -shr 22) -band 1
        $j1  = (($i1 -bxor 1) -bxor $s) -band 1
        $j2  = (($i2 -bxor 1) -bxor $s) -band 1
        $i10 = ($delta -shr 12) -band 0x3ff
        $i11 = ($delta -shr 1)  -band 0x7ff
        $hw1 = [uint16](0xf000 -bor ($s -shl 10) -bor $i10)
        $hw2 = [uint16](0xd000 -bor ($j1 -shl 13) -bor ($j2 -shl 11) -bor $i11)
        return @($hw1, $hw2)
    }
    $blDelta = [int]($hookAddr - ($stageBase + $blOff + 4))
    $blHws = Encode-Thumb2BL $blDelta
    [Array]::Copy([BitConverter]::GetBytes($blHws[0]), 0, $newLnx, $blOff, 2)
    [Array]::Copy([BitConverter]::GetBytes($blHws[1]), 0, $newLnx, $blOff + 2, 2)

    [uint64]$sum = 0
    for ($i = 0; $i -lt $newLnx.Length; $i += 4) {
        $sum = ($sum + [uint64][BitConverter]::ToUInt32($newLnx, $i)) -band [uint64]0xffffffffL
    }
    [uint32]$sum32 = [uint32]$sum
    [uint32]$wordCnt = [uint32]($newLnx.Length / 4)

    $newSapp = New-Object byte[] $sapp.Length
    [Array]::Copy($sapp, 0, $newSapp, 0, $sapp.Length)

    $m6 = Encode-Thumb2Movw 6 $newLnx.Length
    [Array]::Copy([BitConverter]::GetBytes($m6[0]), 0, $newSapp, $offMovwR6, 2)
    [Array]::Copy([BitConverter]::GetBytes($m6[1]), 0, $newSapp, $offMovwR6 + 2, 2)
    $m5 = Encode-Thumb2Movw 5 ([int]$wordCnt)
    [Array]::Copy([BitConverter]::GetBytes($m5[0]), 0, $newSapp, $offMovwR5, 2)
    [Array]::Copy([BitConverter]::GetBytes($m5[1]), 0, $newSapp, $offMovwR5 + 2, 2)
    [Array]::Copy([BitConverter]::GetBytes($sum32), 0, $newSapp, $offSum32, 4)

    $outLnx  = Join-Path $OutDir 'LNXSTG.BIN'
    $outSapp = Join-Path $OutDir 'SAPP.BIN'
    [System.IO.File]::WriteAllBytes($outLnx, $newLnx)
    [System.IO.File]::WriteAllBytes($outSapp, $newSapp)

    Write-Output ("BUILT {0}: {1} bytes ({2} words), hook=+{3}B @ 0x{4:x8}, sum32=0x{5:x8}" -f $outLnx, $newLnx.Length, $wordCnt, $hookBytes.Length, $hookAddr, $sum32)
    Write-Output ("=== VERIFY PATCHED LNXSTG+0x{0:x4} ===" -f $blOff)
    & $objdump -D -b binary -m arm -M force-thumb --adjust-vma=0x7f104000 --start-address=($stageBase + $blOff - 2) --stop-address=($stageBase + $blOff + 6) $outLnx
    Write-Output "=== VERIFY PATCHED SAPP ==="
    & $objdump -D -b binary -m arm -M force-thumb --start-address=($offMovwR6) --stop-address=($offMovwR6 + 4) $outSapp
    & $objdump -D -b binary -m arm -M force-thumb --start-address=($offMovwR5) --stop-address=($offMovwR5 + 4) $outSapp
    Write-Output ("=== VERIFY HOOK ENTRY @ 0x{0:x8} ===" -f $hookAddr)
    & $objdump -D -b binary -m arm -M force-thumb --adjust-vma=0x7f104000 --start-address=$hookAddr --stop-address=($hookAddr + 0x2c) $outLnx
} finally {
    Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
}
