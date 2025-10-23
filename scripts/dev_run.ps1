param(
    [string]$HostPort = "8000"
)

Write-Host "Starting API on http://127.0.0.1:$HostPort ..."
python -m uvicorn backend.app:app --host 127.0.0.1 --port $HostPort --reload

