$ErrorActionPreference = 'Stop'
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.lock
& .\.venv\Scripts\python.exe -m pip install -e .
& .\.venv\Scripts\python.exe -m pip list --format=freeze | Set-Content -Encoding utf8 requirements-resolved.lock
Write-Host 'Environment ready. Runtime pins: requirements.lock; resolved environment recorded in requirements-resolved.lock.'
