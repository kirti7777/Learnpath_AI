@echo off
echo ===================================================
echo Starting LearnPath AI - Flask Application & SQLite
echo ===================================================

REM Try system python first
where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python app.py
    goto end
)

REM Try Anaconda python if system python is not in PATH
if exist "C:\Users\KIRTI\anaconda3\python.exe" (
    echo Using Anaconda Python environment...
    "C:\Users\KIRTI\anaconda3\python.exe" app.py
    goto end
)

echo [ERROR] Python not found in PATH or standard installation.
echo Please install Python 3.x or add Anaconda to your PATH.
pause

:end
