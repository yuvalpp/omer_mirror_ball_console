@echo off
setlocal
cd /d "%~dp0"
set "NET=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319"
if not exist "%NET%\csc.exe" set "NET=%SystemRoot%\Microsoft.NET\Framework\v4.0.30319"
"%NET%\csc.exe" /nologo /target:winexe /out:DmxConsole.exe /r:System.Windows.Forms.dll /r:System.Drawing.dll DmxConsole.cs
if errorlevel 1 (
  echo Could not compile DmxConsole. Check .NET Framework.
  pause
  exit /b 1
)
start "" "%~dp0DmxConsole.exe"
