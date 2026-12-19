@echo off
rem Links the overlay folders in this repo into SimHub's DashTemplates folder.
rem Close SimHub first. Safe to run again: it skips links that already exist.
setlocal
set "DASH=C:\Program Files (x86)\SimHub\DashTemplates"
set "REPO=%~dp0"
if "%REPO:~-1%"=="\" set "REPO=%REPO:~0,-1%"

call :link "_Niftyfi.sh Relative"
call :link "_Niftyfi.sh Rejoin"
call :link "_Niftyfi.sh Fuel"
call :link "_Niftyfi.sh Modes"
echo.
pause
exit /b

:link
set "NAME=%~1"
rem Remove an empty leftover folder (rmdir without /s only removes empty folders, or a link itself).
if exist "%DASH%\%NAME%" rmdir "%DASH%\%NAME%" 2>nul
if exist "%DASH%\%NAME%" (
  echo %NAME%: could not replace the existing folder. It has files in it or is in use.
) else (
  mklink /J "%DASH%\%NAME%" "%REPO%\%NAME%"
)
exit /b
