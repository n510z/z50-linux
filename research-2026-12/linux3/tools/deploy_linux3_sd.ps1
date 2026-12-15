param(
    [string]$CardRoot = 'E:\',
    [string]$BootDir  = 'Z:\proshivka\linux3\boot',
    [string]$PlayBin  = 'Z:\proshivka\linux3\bin\z50play4k'
)
$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $CardRoot)) {
    throw "SD card not found at $CardRoot"
}

$backupDir = Join-Path $CardRoot 'linux-backup-before-linux3-kernel'
if (-not (Test-Path -LiteralPath $backupDir)) {
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
    foreach ($f in @('ZIMAGE', 'Z50.DTB', 'LNXSTG.BIN', 'SAPP.BIN')) {
        $src = Join-Path $CardRoot $f
        if (Test-Path -LiteralPath $src) {
            Copy-Item -LiteralPath $src -Destination (Join-Path $backupDir $f) -Force
        }
    }
    Write-Host "Backed up current boot files to $backupDir"
} else {
    Write-Host "Backup already exists at $backupDir (preserving original)"
}

$files = @(
    @{ Src = (Join-Path $BootDir 'ZIMAGE');     Dst = (Join-Path $CardRoot 'ZIMAGE') },
    @{ Src = (Join-Path $BootDir 'Z50.DTB');    Dst = (Join-Path $CardRoot 'Z50.DTB') },
    @{ Src = (Join-Path $BootDir 'LNXSTG.BIN'); Dst = (Join-Path $CardRoot 'LNXSTG.BIN') },
    @{ Src = (Join-Path $BootDir 'SAPP.BIN');   Dst = (Join-Path $CardRoot 'SAPP.BIN') }
)
if (Test-Path -LiteralPath $PlayBin) {
    $files += @{ Src = $PlayBin; Dst = (Join-Path $CardRoot 'z50play4k') }
}

foreach ($entry in $files) {
    $wantSha = (Get-FileHash -LiteralPath $entry.Src -Algorithm SHA256).Hash.ToLowerInvariant()
    $size = (Get-Item -LiteralPath $entry.Src).Length
    Copy-Item -LiteralPath $entry.Src -Destination $entry.Dst -Force
    $gotSha = (Get-FileHash -LiteralPath $entry.Dst -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($gotSha -ne $wantSha) {
        throw "SHA-256 mismatch on $($entry.Dst)! want=$wantSha got=$gotSha"
    }
    Write-Host ("DEPLOYED & VERIFIED {0} ({1} bytes, sha256={2})" -f $entry.Dst, $size, $gotSha)
}
Write-Host "ALL LINUX3 FILES DEPLOYED & VERIFIED ON $CardRoot"
