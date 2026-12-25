@echo off
rem (started from PowerShell 7, its modules would be looked for by this older one)
set PSModulePath=
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup\get-tyrian-2000.ps1"
pause
