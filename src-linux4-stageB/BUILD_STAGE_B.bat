@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
echo Nikon Z50 - Linux v4z / Retro 33B - DMA + Snes9x 16020 Hz
echo Full Linux 6.1.176 kernel build in WSL 2. No SD writes.
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File ".\Build.ps1" -Full %*
set "RC=%ERRORLEVEL%"
popd
if "%RC%"=="0" (echo DONE) else (echo ERROR - read the messages above and logs)
if not defined Z50_NONINTERACTIVE pause
exit /b %RC%
