# Starts the API (port 8000) and the web interface (port 3000), each in its own window.
$root = $PSScriptRoot
if (-not (Test-Path "$root\frontend\node_modules")) { npm install --prefix "$root\frontend" }
Start-Process powershell -WorkingDirectory $root -ArgumentList '-NoExit', '-Command', '.\.venv\Scripts\python -m uvicorn app.main:app --reload'
Start-Process powershell -WorkingDirectory "$root\frontend" -ArgumentList '-NoExit', '-Command', 'npm run dev'
Write-Host "Open http://localhost:3000"
