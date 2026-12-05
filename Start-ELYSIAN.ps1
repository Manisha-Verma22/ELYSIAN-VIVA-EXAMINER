$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend\AI-Viva-Examiner-Frontend'
$pythonEnv = Join-Path $backend '.venv'
$python = Join-Path $pythonEnv 'Scripts\python.exe'
$requirements = Join-Path $root 'requirements.txt'

Write-Host 'ELYSIAN first-run setup' -ForegroundColor Cyan
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw 'Python 3.10+ launcher not found. Install Python 3.10 or newer and enable the Python launcher.' }
if (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npm -ErrorAction SilentlyContinue)) { throw 'Node.js and npm not found. Install Node.js 18 or newer, then reopen PowerShell.' }
& py -3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.10 or newer is required.' }

if (-not (Test-Path $python)) {
    Write-Host 'Creating the Python environment...'
    & py -3 -m venv $pythonEnv
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the Python environment.' }
}
Write-Host 'Installing backend requirements...'
& $python -m pip install -r $requirements
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed. Check your internet connection and rerun this script.' }

$envFile = Join-Path $backend '.env'
if (-not (Test-Path $envFile)) { Copy-Item (Join-Path $backend '.env.example') $envFile }
$envText = Get-Content -LiteralPath $envFile -Raw
if ($envText -match '(?m)^SECRET_KEY=(GENERATE_ON_FIRST_RUN|change-me-to-a-long-random-string)\s*$') {
    $bytes = New-Object byte[] 48
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    $secret = [Convert]::ToBase64String($bytes)
    $envText = [regex]::Replace($envText, '(?m)^SECRET_KEY=(GENERATE_ON_FIRST_RUN|change-me-to-a-long-random-string)\s*$', "SECRET_KEY=$secret")
    Set-Content -LiteralPath $envFile -Value $envText -Encoding utf8
}
$modules = Join-Path $frontend 'node_modules'
if (-not (Test-Path $modules)) {
    Write-Host 'Installing dashboard requirements...'
    Push-Location $frontend
    try {
        & npm ci
        if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed. Check your internet connection and rerun this script.' }
    } finally { Pop-Location }
}

Write-Host 'Preparing demo database...'
Push-Location $backend
try {
    & $python -m app.seed
    if ($LASTEXITCODE -ne 0) { throw 'Could not prepare the demo database.' }
} finally { Pop-Location }

Write-Host 'Starting backend and dashboard...'
Start-Process -FilePath $python -ArgumentList @('-m','uvicorn','app.main:app','--reload','--port','8000') -WorkingDirectory $backend
Start-Process -FilePath $env:ComSpec -ArgumentList @('/k','npm run dev') -WorkingDirectory $frontend
Start-Sleep -Seconds 4
Start-Process 'http://localhost:5173'
Write-Host 'Dashboard: http://localhost:5173' -ForegroundColor Green
Write-Host 'API docs:  http://localhost:8000/docs' -ForegroundColor Green
Write-Host 'Leave the two server windows open while using the app.'




