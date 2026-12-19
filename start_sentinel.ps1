$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"

$bp = Join-Path $backend "venv\Scripts\python.exe"
$fp = Join-Path $frontend "venv\Scripts\python.exe"

if (!(Test-Path $bp)) {
    Write-Host "Backend Python environment missing. Create it using the README instructions." -ForegroundColor Red
    exit 1
}
if (!(Test-Path $fp)) {
    Write-Host "Frontend Python environment missing. Create it using the README instructions." -ForegroundColor Red
    exit 1
}

if (!(Get-NetTCPConnection -LocalPort 8004 -State Listen -ErrorAction SilentlyContinue)) {
    Start-Process $bp `
        -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 8004" `
        -WorkingDirectory $backend `
        -RedirectStandardOutput "$backend\backend.log" `
        -RedirectStandardError "$backend\backend-error.log"
}

if (!(Get-NetTCPConnection -LocalPort 8501 -State Listen -ErrorAction SilentlyContinue)) {
    Start-Process $fp `
        -ArgumentList "-m streamlit run app.py --server.port 8501" `
        -WorkingDirectory $frontend `
        -RedirectStandardOutput "$frontend\frontend.log" `
        -RedirectStandardError "$frontend\frontend-error.log"
}

Start-Sleep -Seconds 5
Write-Host "Sentinel startup commands submitted." -ForegroundColor Green
Write-Host "Frontend: http://localhost:8501"
Write-Host "Backend: http://127.0.0.1:8004/docs"
