@echo off
cd /d "%~dp0"
setlocal
set "FINANZAS_PYTHON=python"
if exist ".venv\Scripts\python.exe" set "FINANZAS_PYTHON=%CD%\.venv\Scripts\python.exe"
if exist ".venv\tesseract\bin\tesseract.exe" (
  set "PATH=%CD%\.venv\tesseract\bin;%CD%\.venv\build\msys64\mingw64\bin;%PATH%"
  set "TESSDATA_PREFIX=%CD%\.venv\tesseract\share\tessdata"
)
"%FINANZAS_PYTHON%" -m finanzas.app
if errorlevel 1 pause
