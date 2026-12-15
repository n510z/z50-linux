param([string]$GoExe = 'C:\tmp\z50-linux2-work\L-B-tools\gosdk\go\bin\go.exe')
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
Push-Location (Join-Path $root 'userspace/cmd/z50play4k')
    & (Join-Path $sdk 'bin/gofmt.exe') -w buffer.go gevg_show.go movie.go main.go
    try {
        & $GoExe build -p 4 -trimpath -ldflags='-s -w' -o (Join-Path $root 'runs/v4y/movie') .
        if ($LASTEXITCODE) { throw 'Movie build failed' }
    } finally { Pop-Location }
