# LearnPath AI - PowerShell Runner
Write-Host "===================================================" -ForegroundColor Green
Write-Host "Starting LearnPath AI - Flask Application & SQLite" -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Green

$pythonExe = Get-Command python -ErrorAction SilentlyContinue

if ($pythonExe -and (Test-Path $pythonExe.Source)) {
    & $pythonExe.Source app.py
} elseif (Test-Path "C:\Users\KIRTI\anaconda3\python.exe") {
    Write-Host "Using Anaconda Python environment..." -ForegroundColor Cyan
    & "C:\Users\KIRTI\anaconda3\python.exe" app.py
} else {
    Write-Host "[ERROR] Python was not found in PATH or standard installation." -ForegroundColor Red
    Write-Host "Please install Python 3.x or ensure Anaconda is accessible." -ForegroundColor Yellow
}
