param(
    [string]$BaseInitrd = 'Z:\proshivka\линукс\out\r109-settings-priority\INITRD.GZ',
    [string]$OutInitrd  = 'Z:\proshivka\linux3\boot\INITRD.GZ',
    [string]$InitBin    = 'Z:\proshivka\linux3\initrd-src\init',
    [string]$SessionSh  = 'Z:\proshivka\linux3\initrd-src\session.sh',
    [string]$MountSh    = 'Z:\proshivka\linux3\initrd-src\mount.sh',
    [string]$InputPy    = 'Z:\proshivka\linux3\initrd-src\input.py',
    [string]$BtStoreSh  = 'Z:\proshivka\linux3\initrd-src\bluetooth-store.sh'
)
$ErrorActionPreference = 'Stop'

# This older r109 patcher does not generate v3d layer metadata.
if ([Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($InitBin)).Contains('DESK3D.SFS')) {
    throw "For v3d use tools/build_v3d.py (includes LZ4 metadata and loader checksums)."
}

function Read-LFBytes([string]$path) {
    $txt = [System.IO.File]::ReadAllText($path).Replace("`r`n", "`n").Replace("`r", "`n")
    return [System.Text.Encoding]::UTF8.GetBytes($txt)
}

$replacements = @{
    'init'                             = [System.IO.File]::ReadAllBytes($InitBin)
    'etc/z50-desktop/session.sh'       = (Read-LFBytes $SessionSh)
    'etc/z50-desktop/mount.sh'         = (Read-LFBytes $MountSh)
    'etc/z50-desktop/input.py'         = (Read-LFBytes $InputPy)
    'etc/z50-desktop/bluetooth-store.sh' = (Read-LFBytes $BtStoreSh)
}
$replaced = @{}

# Decompress base INITRD.GZ
$fs = [System.IO.File]::OpenRead($BaseInitrd)
$gz = New-Object System.IO.Compression.GZipStream($fs, [System.IO.Compression.CompressionMode]::Decompress)
$inMs = New-Object System.IO.MemoryStream
$gz.CopyTo($inMs)
$gz.Close(); $fs.Close()
$data = $inMs.ToArray()
Write-Host ("Base INITRD cpio uncompressed: {0} bytes" -f $data.Length)

$outMs = New-Object System.IO.MemoryStream
$zeroPad = New-Object byte[] 4

function Write-Pad4([System.IO.MemoryStream]$ms) {
    $rem = [int]($ms.Length % 4)
    if ($rem -ne 0) {
        $ms.Write($zeroPad, 0, 4 - $rem)
    }
}

$off = 0
$entries = 0
while ($off + 110 -le $data.Length) {
    $hdr = [System.Text.Encoding]::ASCII.GetString($data, $off, 110)
    if (-not $hdr.StartsWith('070701')) {
        throw "Invalid newc cpio magic at offset $off"
    }
    $fsize = [Convert]::ToInt32($hdr.Substring(54, 8), 16)
    $nsize = [Convert]::ToInt32($hdr.Substring(94, 8), 16)
    $nameStart = $off + 110
    $name = [System.Text.Encoding]::UTF8.GetString($data, $nameStart, $nsize - 1)
    $dataStart = ($nameStart + $nsize + 3) -band (-bnot 3)
    $nextOff = ($dataStart + $fsize + 3) -band (-bnot 3)

    if ($name -eq 'TRAILER!!!') {
        $outMs.Write($data, $off, 110)
        $outMs.Write($data, $nameStart, $nsize)
        Write-Pad4 $outMs
        # Pad final cpio to 512-byte boundary
        $rem512 = [int]($outMs.Length % 512)
        if ($rem512 -ne 0) {
            $pad512 = New-Object byte[] (512 - $rem512)
            $outMs.Write($pad512, 0, $pad512.Length)
        }
        break
    }

    $entries++
    if ($replacements.ContainsKey($name)) {
        $newBytes = $replacements[$name]
        $newHdr = $hdr.Substring(0, 54) + $newBytes.Length.ToString('X8') + $hdr.Substring(62)
        $hdrBytes = [System.Text.Encoding]::ASCII.GetBytes($newHdr)
        $outMs.Write($hdrBytes, 0, 110)
        $outMs.Write($data, $nameStart, $nsize)
        Write-Pad4 $outMs
        $outMs.Write($newBytes, 0, $newBytes.Length)
        Write-Pad4 $outMs
        $replaced[$name] = $true
        Write-Host ("  REPLACED {0}: {1} -> {2} bytes" -f $name, $fsize, $newBytes.Length)
    } else {
        $outMs.Write($data, $off, 110)
        $outMs.Write($data, $nameStart, $nsize)
        Write-Pad4 $outMs
        if ($fsize -gt 0) {
            $outMs.Write($data, $dataStart, $fsize)
            Write-Pad4 $outMs
        }
    }
    $off = $nextOff
}

foreach ($k in $replacements.Keys) {
    if (-not $replaced.ContainsKey($k)) {
        throw "Expected cpio entry not found in base INITRD.GZ: $k"
    }
}

$outCpio = $outMs.ToArray()
$outFs = [System.IO.File]::Create($OutInitrd)
$outGz = New-Object System.IO.Compression.GZipStream($outFs, [System.IO.Compression.CompressionLevel]::Optimal)
$outGz.Write($outCpio, 0, $outCpio.Length)
$outGz.Close(); $outFs.Close()

$fi = Get-Item $OutInitrd
$sha = (Get-FileHash $OutInitrd -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host ("Wrote {0}: {1} bytes (entries={2}, sha256={3})" -f $OutInitrd, $fi.Length, $entries, $sha)
