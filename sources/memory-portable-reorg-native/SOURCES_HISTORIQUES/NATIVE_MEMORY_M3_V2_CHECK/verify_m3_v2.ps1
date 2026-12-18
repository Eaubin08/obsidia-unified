$ErrorActionPreference = 'Stop'
$repo = "$env:USERPROFILE\.codex\visualizations\2026\11\12\01a1d0f0-7d9b-75a3-ac33-e2008fcb127f\native-memory-m1"
$pack = Split-Path -Parent $MyInvocation.MyCommand.Path
$candidate = Join-Path $pack 'candidate'
if (!(Test-Path -LiteralPath $repo)) { throw 'HOLD_WORKTREE_MISSING' }
Push-Location $repo
try {
    Write-Host '=== M3 V2 WORKTREE READONLY PATCH CHECK ==='
    git apply --check -- (Join-Path $pack 'candidate.patch')
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_V2_PATCH_MISMATCH' }
    Write-Host 'M3_V2_PATCH_CHECK=PASS'

    Write-Host '=== M3 V2 CUMULATIVE STAGED TESTS ==='
    python -B -m pytest `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_intersession_m3.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_runtime_integration.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_live_wiring_v2.py') `
        -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_V2_TESTS' }

    Write-Host '=== M1/M2 REGRESSION ==='
    $temp = Join-Path $env:TEMP ('obsidia_m3_v2_' + [guid]::NewGuid().ToString('N'))
    python -B -m pytest tests/test_obsidia_memory_context_m1_m2_20261114.py `
        "--basetemp=$temp" -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M1_M2_REGRESSION' }
    Write-Host 'M3_V2_STAGED_TESTS=PASS'
    Write-Host 'M1_M2_REGRESSION=PASS'
    Write-Host 'HOST_AUTHORIZATION_REQUIRED=TRUE'
    Write-Host 'DIRECT_APPLY=NONE'
    Write-Host 'KX108_AUTHORITY=UNCHANGED'
    Write-Host 'FREEZE=HOLD'
}
finally { Pop-Location }
