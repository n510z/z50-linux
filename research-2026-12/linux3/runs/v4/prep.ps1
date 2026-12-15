$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$env:ZIG_GLOBAL_CACHE_DIR="$PWD\cache"
$env:ZIG_LOCAL_CACHE_DIR="$PWD\cache"
$env:TEMP="$PWD\cache"
$env:TMP=$env:TEMP
New-Item -ItemType Directory -Force cache | Out-Null
& .\ziglang\zig.exe cc -target arm-linux-gnueabi -mcpu=cortex_a7 -mfpu=none -mfloat-abi=soft -Iinclude -E -dD -P headers.c -o headers.i

