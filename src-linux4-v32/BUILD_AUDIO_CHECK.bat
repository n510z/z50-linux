@echo off
setlocal
pushd "%~dp0" || exit /b 1
if not exist runs\audio30 mkdir runs\audio30
if not exist runs\audio30 goto fail
set "TEMP=%CD%\runs\audio30"
set "TMP=%TEMP%"
set "ZIG_GLOBAL_CACHE_DIR=%TEMP%\cache"
set "ZIG=runs\v4\ziglang\zig.exe"
if not exist "%ZIG%" goto fail
echo Building ARMv7 diagnostic only. No camera or SD access.
"%ZIG%" -cc1 -triple armv7-unknown-linux-gnueabi -target-cpu cortex-a7 -target-feature -neon -target-feature +soft-float -target-feature +soft-float-abi -mfloat-abi soft -target-abi aapcs-linux -ffreestanding -fno-builtin -O2 -emit-obj -o runs\audio30\id.o tools\audio_id30.c || goto fail
"%ZIG%" ld.lld -m armelf_linux_eabi -static -e _start -s -z noexecstack -o runs\audio30\id.test runs\audio30\id.o || goto fail
py\python.exe -B tools\test_audio_id30.py runs\audio30\id.test > runs\audio30\simulation.txt 2>&1
if errorlevel 1 goto testfail
type runs\audio30\simulation.txt
copy /y /b runs\audio30\id.test runs\audio30\id30 >nul || goto fail
echo Passed simulation only. No hardware tested or installed.
popd
pause
exit /b 0
:testfail
type runs\audio30\simulation.txt
:fail
echo Diagnostic build or test failed. Do not deploy.
popd
pause
exit /b 1
