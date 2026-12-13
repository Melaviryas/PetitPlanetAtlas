@echo off
setlocal
cd /d "%~dp0src"
set GOOS=windows
set GOARCH=amd64
set CGO_ENABLED=0
go test -buildvcs=false . || goto fail
go build -buildvcs=false -trimpath -ldflags="-s -w -H windowsgui" -o ..\PetitPlanetAtlas.exe .
if errorlevel 1 goto fail
echo Build complete.
pause
exit /b 0
:fail
echo Build failed. Check that Go 1.24 or later is installed.
pause
exit /b 1
