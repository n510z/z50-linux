@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Build.ps1" -AppsOnly -Full %*
set "RC=%ERRORLEVEL%"
popd
if "%RC%"=="0" (echo DONE) else (echo Build stopped. Check the message above.)
pause
exit /b %RC%
