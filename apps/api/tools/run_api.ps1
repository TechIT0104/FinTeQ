# Runs the API on a given port (default 8000) using the local venv
param(
  [int]$Port = 8000
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSCommandPath
$apiDir = Join-Path $root '..'
$python = Join-Path $apiDir '.venv_api\Scripts\python.exe'

if (-not (Test-Path $python)) {
  Write-Host "Virtual env not found at $python; creating..."
  try {
    & py -3 -m venv (Join-Path $apiDir '.venv_api')
  } catch {
    Write-Host "'py' launcher not found; trying 'python'"
    & python -m venv (Join-Path $apiDir '.venv_api')
  }
}
# Always ensure deps are installed/updated for dev convenience
& $python -m pip install --upgrade pip setuptools wheel | Out-Null
& $python -m pip install -r (Join-Path $apiDir 'requirements.txt') | Out-Null

# Try to free the port if something is listening
try {
  $pid = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty OwningProcess
  if ($pid) {
    Write-Host "Killing existing process on port $Port (PID $pid)"
    taskkill /PID $pid /F | Out-Null
    Start-Sleep -Milliseconds 300
  }
} catch {}

$env:PYTHONUNBUFFERED = '1'
& $python -m uvicorn --app-dir $apiDir app.main:app --host 127.0.0.1 --port $Port
