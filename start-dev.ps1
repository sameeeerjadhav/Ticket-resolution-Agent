# Start backend + frontend for local development
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"

if (-not (Test-Path (Join-Path $backend ".env"))) {
    Copy-Item (Join-Path $backend ".env.example") (Join-Path $backend ".env")
    Write-Host "Created backend/.env from .env.example"
    Write-Host "Optional: set a real GEMINI_API_KEY for full LLM answers."
}

Write-Host "Starting backend on http://127.0.0.1:8000 ..."
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd `"$backend`"; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
)

Start-Sleep -Seconds 3

Write-Host "Starting frontend on http://127.0.0.1:5173 ..."
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd `"$frontend`"; npm run dev -- --host 127.0.0.1 --port 5173"
)

Write-Host ""
Write-Host "Open http://127.0.0.1:5173"
Write-Host "Demo logins:"
Write-Host "  customer@demo.example / Customer123!"
Write-Host "  agent@demo.example / Agent123!"
Write-Host "  admin@demo.example / Admin123!"
