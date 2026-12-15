param([switch]$Check,[switch]$Full,[switch]$AppsOnly,[ValidateRange(0,512)][int]$Jobs=0)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8='1'
$env:PYTHONIOENCODING='utf-8'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$opts = @('-B','-u','tools\run4.py','--jobs',"$Jobs")
if ($Check) {$opts += '--check'}
if ($AppsOnly) {$opts += '--apps-only'}
if ($Full) {$opts += '--full'}
& "$PSScriptRoot\py\python.exe" @opts
exit $LASTEXITCODE
