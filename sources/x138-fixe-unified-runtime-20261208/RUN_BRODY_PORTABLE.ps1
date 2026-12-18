
param(
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$RuntimeArgs
)

$ErrorActionPreference = "Stop"

$Root = $PSScriptRoot

$env:PYTHONUTF8 = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"

$env:PYTHONPATH = $Root

$LocalPython = Join-Path $Root ".venv\Scripts\python.exe"

if (Test-Path $LocalPython) {

    $Python = $LocalPython

} else {

    $Python = (Get-Command python -ErrorAction Stop).Source
}

Push-Location $Root

try {

    Write-Host "OBSIDIA_RUNTIME_ROOT=$Root"
    Write-Host "OBSIDIA_PYTHON=$Python"
    Write-Host "KX108_AUTHORITY=UNCHANGED"
    Write-Host "FREEZE=HOLD"

    & $Python -m brody.runtime_cli @RuntimeArgs

    if ($LASTEXITCODE -ne 0) {

        throw "BRODY_RUNTIME_EXIT=$LASTEXITCODE"
    }

} finally {

    Pop-Location
}
