@echo off
setlocal
rem Turns your own copy of the game's files into an English rePatch folder.
set "FILES=allpac.mrg allpac.hed marf.mrg marn.mrg popf.mrg popn.mrg"
set "SRC=%~1"
if "%SRC%"=="" set /p "SRC=Drag your game's image folder onto this window, then press Enter: "
set "SRC=%SRC:"=%"
set "UPD=%~2"
if "%UPD%"=="" set /p "UPD=Did you install the official 1.01 update? (y/n): "
if not defined UPD set "UPD=n"
rem The 1.01 update re-voices a few lines and fixes route flags, so it needs its own script.
set "SCRIPT=allscr.mrg"
if /i "%UPD:~0,1%"=="y" set "SCRIPT=allscr-1.01.mrg"
set "OUT=%~dp0rePatch\PCSG00122\image"
if not exist "%SRC%\allscr.mrg" (
  echo Can't find allscr.mrg in "%SRC%".
  echo Point this at the "image" folder from ux0:app\PCSG00122, copied to your PC.
  goto :end_fail
)
if not exist "%OUT%" mkdir "%OUT%"
echo Patching allscr.mrg (%SCRIPT%) ...
"%~dp0tools\xdelta3.exe" -d -f -s "%SRC%\allscr.mrg" "%~dp0patches\%SCRIPT%.xdelta" "%OUT%\allscr.mrg" || goto :mismatch
for %%F in (%FILES%) do (
  echo Patching %%F ...
  "%~dp0tools\xdelta3.exe" -d -f -s "%SRC%\%%F" "%~dp0patches\%%F.xdelta" "%OUT%\%%F" || goto :mismatch
)
echo.
echo Done. Copy the "rePatch" folder next to this file onto ux0: of your Vita.
if not defined NOPAUSE pause
exit /b 0
:mismatch
echo.
echo This file is still encrypted, or isn't the game version the patch was made for
echo (PCSG00122; copy the files from ux0:app, not ux0:patch). Nothing was changed on your Vita.
rd /s /q "%~dp0rePatch" 2>nul
:end_fail
if not defined NOPAUSE pause
exit /b 1
