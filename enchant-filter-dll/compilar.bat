@echo off
rem Compila a proxy binkw32.dll (x86) e copia para a pasta do client.
set VSWHERE="%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
for /f "usebackq delims=" %%i in (`%VSWHERE% -latest -property installationPath`) do set VS=%%i
call "%VS%\VC\Auxiliary\Build\vcvars32.bat" || exit /b 1
cd /d "%~dp0"
cl /nologo /LD /O2 /W3 dllmain.cpp /Fe:binkw32.dll /link /NODEFAULTLIB:MSVCRT kernel32.lib user32.lib || exit /b 1
echo OK: binkw32.dll gerada
