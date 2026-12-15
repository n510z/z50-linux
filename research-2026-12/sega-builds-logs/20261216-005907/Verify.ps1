param([Parameter(Mandatory=$true)][string]$CardRoot)
$ErrorActionPreference = 'Stop'
$manifest = Join-Path $PSScriptRoot 'SHA256.txt'
$expected = @('RETRO/PLAYER.TGZ','INITRD.GZ','Z50.DTB','LNXSTG.BIN','SAPP.BIN')
$rows = @(Get-Content -LiteralPath $manifest)
if ($rows.Count -ne $expected.Count) { throw 'Invalid manifest' }
foreach ($name in $expected) {
    $line = @($rows | Where-Object { $_.EndsWith("  $name") })
    if ($line.Count -ne 1 -or $line[0] -notmatch '^[a-f0-9]{64}  ') { throw "Manifest mismatch for $name" }
    $path = Join-Path $CardRoot $name
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $line[0].Substring(0,64)) { throw "Hash mismatch for $name" }
    Write-Output "OK $name"
}
Write-Output 'RETRO3 verified'
