<#
.SYNOPSIS
    Builds Nikon Z50 NKA1 application (z50_h264_diff_trace.c -> SNAKE.NKA)
    using arm-none-eabi-gcc and exact build_nka.py 2-pass linker + NKA1 packer.
#>
param(
    [string]$Source    = 'Z:\proshivka\linux3\nka\z50_h264_diff_trace.c',
    [string]$Entry     = 'h264_diff_main',
    [string]$TaskName  = 'HC13DIFF',
    [string]$OutNka    = 'Z:\proshivka\linux3\nka\SNAKE.NKA',
    [string]$VerifyRef = 'Z:\proshivka\линукс\out\h264-stock-trace\v12\SNAKE.NKA'
)
$ErrorActionPreference = 'Stop'

$gcc = 'Z:\proshivka\firewere\.toolchain\xpack-arm-none-eabi-gcc-15.2.1-1.1\bin\arm-none-eabi-gcc.exe'
$inc1 = 'Z:\proshivka\firewere\firmware\include'
$inc2 = 'Z:\proshivka\emulator\tools\nka'

# Exact binascii.crc_hqx(bytes, 0) = CRC-16/XMODEM (poly 0x1021, init 0)
function Get-CrcHqx([byte[]]$data, [int]$offset = 0, [int]$length = -1) {
    if ($length -lt 0) { $length = $data.Length - $offset }
    [uint32]$crc = 0
    for ($i = $offset; $i -lt ($offset + $length); $i++) {
        $crc = $crc -bxor ([uint32]$data[$i] -shl 8)
        for ($b = 0; $b -lt 8; $b++) {
            if (($crc -band 0x8000) -ne 0) {
                $crc = (($crc -shl 1) -bxor 0x1021) -band 0xffff
            } else {
                $crc = ($crc -shl 1) -band 0xffff
            }
        }
    }
    return [uint16]$crc
}

# Self-verify CRC algorithm against existing working v12/SNAKE.NKA!
if (Test-Path $VerifyRef) {
    $ref = [System.IO.File]::ReadAllBytes($VerifyRef)
    $refMagic  = [BitConverter]::ToUInt32($ref, 0)
    $refHdrSz  = [BitConverter]::ToUInt16($ref, 4)
    $refImgSz  = [BitConverter]::ToUInt32($ref, 8)
    $refCrc    = [BitConverter]::ToUInt16($ref, 34)
    $calcCrc   = Get-CrcHqx $ref $refHdrSz $refImgSz
    if ($refMagic -ne 0x31414b4e -or $refCrc -ne $calcCrc) {
        throw ("CRC self-check FAILED against {0}: header=0x{1:x4} calc=0x{2:x4}" -f $VerifyRef, $refCrc, $calcCrc)
    }
    Write-Output ("Self-check OK vs v12/SNAKE.NKA (magic=NKA1, hdr={0}, img={1}, crc=0x{2:x4})" -f $refHdrSz, $refImgSz, $calcCrc)
}

function Parse-Elf([string]$elfPath) {
    $d = [System.IO.File]::ReadAllBytes($elfPath)
    if ($d[0] -ne 0x7f -or $d[1] -ne 0x45 -or $d[2] -ne 0x4c -or $d[3] -ne 0x46) { throw "Not ELF" }
    $shoff = [BitConverter]::ToUInt32($d, 0x20)
    $shentsize = [BitConverter]::ToUInt16($d, 0x2e)
    $shnum = [BitConverter]::ToUInt16($d, 0x30)
    $shstrndx = [BitConverter]::ToUInt16($d, 0x32)

    $raw = @()
    for ($i = 0; $i -lt $shnum; $i++) {
        $base = [int]($shoff + $i * $shentsize)
        $raw += [pscustomobject]@{
            nameOff = [BitConverter]::ToUInt32($d, $base + 0)
            type    = [BitConverter]::ToUInt32($d, $base + 4)
            flags   = [BitConverter]::ToUInt32($d, $base + 8)
            addr    = [BitConverter]::ToUInt32($d, $base + 12)
            offset  = [BitConverter]::ToUInt32($d, $base + 16)
            size    = [BitConverter]::ToUInt32($d, $base + 20)
            link    = [BitConverter]::ToUInt32($d, $base + 24)
            info    = [BitConverter]::ToUInt32($d, $base + 28)
        }
    }
    function Read-CStr([uint32]$tblOff, [uint32]$off) {
        $p = [int]($tblOff + $off)
        $e = $p
        while ($e -lt $d.Length -and $d[$e] -ne 0) { $e++ }
        return [System.Text.Encoding]::ASCII.GetString($d, $p, $e - $p)
    }
    $strTblOff = $raw[$shstrndx].offset
    foreach ($s in $raw) { Add-Member -InputObject $s -NotePropertyName name -NotePropertyValue (Read-CStr $strTblOff $s.nameOff) }

    $syms = @{}
    foreach ($s in $raw) {
        if ($s.type -eq 2) { # SHT_SYMTAB
            $symStrOff = $raw[$s.link].offset
            for ($at = [int]$s.offset; $at -lt [int]($s.offset + $s.size); $at += 16) {
                $n = [BitConverter]::ToUInt32($d, $at)
                $val = [BitConverter]::ToUInt32($d, $at + 4)
                if ($n -ne 0) { $syms[(Read-CStr $symStrOff $n)] = $val }
            }
        }
    }

    $absTypes = @(2, 38)
    $relTypes = @(0, 3, 10, 25, 28, 29, 30, 40, 42, 51, 102, 103)
    $sites = [System.Collections.Generic.List[uint32]]::new()
    foreach ($s in $raw) {
        if ($s.type -ne 9) { continue } # SHT_REL
        if (($raw[$s.info].flags -band 2) -eq 0) { continue } # SHF_ALLOC
        for ($at = [int]$s.offset; $at -lt [int]($s.offset + $s.size); $at += 8) {
            $off = [BitConverter]::ToUInt32($d, $at)
            $info = [BitConverter]::ToUInt32($d, $at + 4)
            $kind = [int]($info -band 0xff)
            if ($absTypes -contains $kind) { $sites.Add($off) }
            elseif ($relTypes -notcontains $kind) { throw "Unsupported reloc kind $kind at 0x$($off.ToString('x'))" }
        }
    }
    $sortedSites = ($sites | Sort-Object)
    return [pscustomobject]@{ Data=$d; Sections=$raw; Symbols=$syms; Relocs=@($sortedSites) }
}

$ldScript = @'
SECTIONS {
  . = 0;
  .text : { *(.text*) *(.rodata*) }
  .data : { *(.data*) }
  . = ALIGN(4);
  __image_end = .;
  . = . + RELOC_BYTES;
  .bss (NOLOAD) : { *(.bss*) *(COMMON) }
  . = ALIGN(4);
  __bss_end = .;
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.ARM.attributes) *(.note*) }
}
'@

$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("z50nka_" + [Guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $tmp -Force | Out-Null
try {
    $ldFile = Join-Path $tmp 'app.ld'
    [System.IO.File]::WriteAllText($ldFile, $ldScript, [System.Text.Encoding]::ASCII)

    function Build-Pass([string]$name, [int]$relocBytes) {
        $elfOut = Join-Path $tmp "$name.elf"
        $args = @(
            '-mcpu=cortex-a7', '-mthumb', '-mfloat-abi=soft', '-Os',
            '-ffreestanding', '-fno-builtin', '-nostdlib', '-fno-pic', '-fno-common',
            '-ffunction-sections', '-fdata-sections', '-Wall', '-Wextra', '-Werror',
            '-Wno-unused-function', "-I$inc1", "-I$inc2", '-mword-relocations',
            '-T', $ldFile, '-Wl,-q', '-Wl,--no-warn-rwx-segments', '-Wl,--gc-sections', "-Wl,-e,$Entry",
            "-Wl,--defsym=RELOC_BYTES=$relocBytes", '-o', $elfOut, $Source
        )
        $out = & $gcc @args 2>&1
        if ($LASTEXITCODE -ne 0) { throw "gcc failed ($name):`n$($out -join "`n")" }
        return Parse-Elf $elfOut
    }

    $p1 = Build-Pass 'pass1' 0
    $cnt = $p1.Relocs.Count
    $p2 = Build-Pass 'pass2' (4 * $cnt)
    if ($p2.Relocs.Count -ne $cnt) { throw "Relocation count changed between passes" }

    $secText = $p2.Sections | Where-Object { $_.name -eq '.text' } | Select-Object -First 1
    $secData = $p2.Sections | Where-Object { $_.name -eq '.data' } | Select-Object -First 1
    if ($secText.addr -ne 0) { throw ".text addr != 0" }

    $imgEnd = [int]$p2.Symbols['__image_end']
    $bssEnd = [int]$p2.Symbols['__bss_end']
    $img = New-Object byte[] ($imgEnd + 4 * $cnt)
    [Array]::Copy($p2.Data, [int]$secText.offset, $img, 0, [int]$secText.size)
    if ($secData -and $secData.size -gt 0) {
        [Array]::Copy($p2.Data, [int]$secData.offset, $img, [int]$secData.addr, [int]$secData.size)
    }
    for ($i = 0; $i -lt $cnt; $i++) {
        $site = $p2.Relocs[$i]
        if (($site -band 3) -ne 0 -or $site -gt ($imgEnd - 4)) { throw "Bad reloc site 0x$($site.ToString('x'))" }
        $rb = [BitConverter]::GetBytes([uint32]$site)
        [Array]::Copy($rb, 0, $img, $imgEnd + 4 * $i, 4)
    }

    $bss = $bssEnd - $img.Length
    if ($bss -lt 0 -or ($img.Length -band 3) -ne 0) { throw "Bad layout: bss=$bss len=$($img.Length)" }
    $entryAddr = [uint32]$p2.Symbols[$Entry]
    $crc = Get-CrcHqx $img 0 $img.Length

    # Pack 52-byte NKA1 header: '<IHHIIIIIIHH16s'
    $ms = New-Object System.IO.MemoryStream
    $bw = New-Object System.IO.BinaryWriter $ms
    $bw.Write([uint32]0x31414b4e)   # MAGIC 'NKA1'
    $bw.Write([uint16]52)           # header size
    $bw.Write([uint16]1)            # version
    $bw.Write([uint32]$img.Length)  # image_size
    $bw.Write([uint32]$bss)         # bss_size
    $bw.Write([uint32]$entryAddr)   # entry (Thumb bit set)
    $bw.Write([uint32]$imgEnd)      # reloc_off
    $bw.Write([uint32]$cnt)         # reloc_count
    $bw.Write([uint32]0x4000)       # stack_size
    $bw.Write([uint16]0x26)         # task_prio
    $bw.Write([uint16]$crc)         # crc_hqx
    $nameBytes = New-Object byte[] 16
    $nb = [System.Text.Encoding]::ASCII.GetBytes($TaskName)
    [Array]::Copy($nb, 0, $nameBytes, 0, [Math]::Min(16, $nb.Length))
    $bw.Write($nameBytes)
    $bw.Write($img)
    $final = $ms.ToArray()

    $outDir = Split-Path -Parent $OutNka
    if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir -Force | Out-Null }
    [System.IO.File]::WriteAllBytes($OutNka, $final)
    $sha = (Get-FileHash -LiteralPath $OutNka -Algorithm SHA256).Hash.ToLowerInvariant()
    Write-Output ("BUILT {0}: bytes={1} image={2} bss={3} entry=0x{4:x} relocs={5} crc=0x{6:x4} sha256={7}" -f $OutNka, $final.Length, $img.Length, $bss, $entryAddr, $cnt, $crc, $sha)
} finally {
    Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
}
