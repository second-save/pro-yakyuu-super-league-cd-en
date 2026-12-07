@echo off
rem Usage: apply.bat "C:\path\to\folder with the original .cue and .bin files"
rem Put xdelta3.exe (https://github.com/jmacd/xdelta-gpl/releases) next to this file, or use Delta Patcher.
setlocal
set "SRC=%~1"
if "%SRC%"=="" (echo usage: apply.bat "C:\path\to\original\folder" & exit /b 1)
set "HERE=%~dp0"
set "NAME=Pro Yakyuu Super League CD (Japan)"
set "OUT=%HERE%Pro Yakyuu Super League CD (English)"
if not exist "%SRC%\%NAME% (Track 01).bin" (echo not found: "%SRC%\%NAME% (Track 01).bin" & exit /b 1)
if not exist "%OUT%" mkdir "%OUT%"
copy /y "%SRC%\%NAME%.cue" "%OUT%\" >nul || exit /b 1
copy /y "%SRC%\%NAME% (Track *).bin" "%OUT%\" >nul || exit /b 1
echo Patching track 01
"%HERE%xdelta3.exe" -d -f -s "%SRC%\%NAME% (Track 01).bin" "%HERE%patches\Track 01.xdelta" "%OUT%\%NAME% (Track 01).bin" || exit /b 1
echo Done: %OUT%
