# Assemble v4x from the pinned v4w release, test locally. No USB writes.
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    & .\tools\compile_v4x.ps1
    $env:PYTHONUTF8='1'
    python -B tools/build_v4x.py | Tee-Object runs/v4x/build.txt
    if ($LASTEXITCODE) { throw 'package' }
    python -B -u tools/test_v4x.py runs/v4x/release | Tee-Object runs/v4x/test2.txt
    if ($LASTEXITCODE) { throw 'stage' }
    python -B -u tools/test_v4x_initrd.py | Tee-Object runs/v4x/ramtest.txt
    if ($LASTEXITCODE) { throw 'initramfs relocation' }
    python -B runs/v4x/testbars.py
    if ($LASTEXITCODE) { throw 'overlay setup' }
    $env:GOOS='windows'
    $env:GOARCH='amd64'
    & 'C:\tmp\z50-linux2-work\L-B-tools\gosdk\go\bin\go.exe' run runs/v4x/bars.go | Tee-Object runs/v4x/bars.txt
    if ($LASTEXITCODE) { throw 'overlay' }
    python -B -u runs/v4x/smoke.py tests-x nosd-x click-x | Tee-Object runs/v4x/smoke.txt
    if ($LASTEXITCODE) { throw 'Linux ARM' }
} finally { Pop-Location }
