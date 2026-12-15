@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
echo Nikon Z50 - Linux v4z / Retro 33A - Snes9x 16020 Hz
echo Local build with the v32 kernel. No SD writes.
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File ".\Build.ps1" -AppsOnly -Full %*
set "RC=%ERRORLEVEL%"
popd
if "%RC%"=="0" (echo DONE) else (echo ERROR - read the messages above and logs)
if not defined Z50_NONINTERACTIVE pause
exit /b %RC%
