param([switch]$CompileOnly,[switch]$ExperimentalSDR50,[string]$GoExe = 'C:\tmp\z50-linux2-work\L-B-tools\gosdk\go\bin\go.exe')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$lab = Join-Path $root 'runs\v3d'
$GoExe = (Resolve-Path -LiteralPath $GoExe).Path
$sdk = Split-Path -Parent (Split-Path -Parent $GoExe)
foreach ($rel in 'src\image\jpeg\reader.go','src\net\http\httptest\server.go','src\net\unixsock.go','src\crypto\internal\fips140\pbkdf2\pbkdf2.go') {
    if (!(Test-Path -LiteralPath (Join-Path $sdk $rel))) { throw "Incomplete Go SDK, missing $rel" }
}
# Run in a fresh PowerShell process to keep build environment local.
$env:GOOS='linux'
$env:GOARCH='arm'
$env:GOARM='7,softfloat'
$env:CGO_ENABLED='0'
$env:GOTELEMETRY='off'
$env:GOTOOLCHAIN='local'
$env:GOENV='off'
$env:GOROOT=$sdk
$env:GOCACHE=Join-Path $lab 'gocache'
$env:TMP=Join-Path $lab 'tmp'
$env:TEMP=$env:TMP
$env:GOTMPDIR=$env:TMP
$env:GOPATH=Join-Path $lab 'gopath'
$env:APPDATA=Join-Path $lab 'goapp'
New-Item -ItemType Directory -Force -Path $env:TMP,$env:GOCACHE,$env:APPDATA | Out-Null
Push-Location (Join-Path $root 'initrd-src')
try {
    & $GoExe test -p 6 -trimpath -c -o (Join-Path $root 'runs/v4/tests.arm') .
    if ($LASTEXITCODE) { throw 'ARM test compilation failed' }
    & $GoExe build -p 6 -trimpath -ldflags='-s -w' -o init .
    if ($LASTEXITCODE) { throw 'ARM build failed' }
    if ($CompileOnly) { return }
    Push-Location (Join-Path $root 'userspace/cmd/z50play4k')
    try {
        & $GoExe build -p 4 -trimpath -ldflags='-s -w' -o (Join-Path $root 'runs/v4w/movie') .
        if ($LASTEXITCODE) { throw 'Movie build failed' }
    } finally { Pop-Location }
    python -B (Join-Path $root 'runs/v4/cc.py') quick media reader keys input
    if ($LASTEXITCODE) { throw 'C clients failed' }
    python -B (Join-Path $PSScriptRoot 'build_v4.py')
    if ($LASTEXITCODE) { throw 'Packaging failed' }
    $profiles = @(Join-Path $root 'runs/v4/release')
    if ($ExperimentalSDR50) {
        $profiles += Join-Path $root 'runs/v4/sdr50'
        python -B (Join-Path $PSScriptRoot 'v4_sdr50.py')
        if ($LASTEXITCODE) { throw 'SDR50 packaging failed' }
    }
    python -B (Join-Path $PSScriptRoot 'test_v4_stage.py') @profiles
    if ($LASTEXITCODE) { throw 'SRAM stage relocation regression failed' }
    python -B (Join-Path $PSScriptRoot 'build_v4w.py')
    if ($LASTEXITCODE) { throw 'v4w packaging failed' }
    python -B (Join-Path $PSScriptRoot 'test_v4w.py') (Join-Path $root 'runs/v4w/release')
    if ($LASTEXITCODE) { throw 'v4w checks failed' }
    python -B (Join-Path $PSScriptRoot 'v4w_romtest.py') | Tee-Object -FilePath (Join-Path $root 'runs/v4w/romtest.txt')
    if ($LASTEXITCODE) { throw 'v4w ROM interface test failed' }
} finally {
    Pop-Location
}
Write-Output "Candidate in $root\runs\v4w\release. No card writes."
