$ErrorActionPreference = 'Stop'
$repo = "$env:USERPROFILE\.codex\visualizations\2026\11\12\01a1d0f0-7d9b-75a3-ac33-e2008fcb127f\native-memory-m1"
$pack = Split-Path -Parent $MyInvocation.MyCommand.Path
$candidate = Join-Path $pack 'candidate'
if (!(Test-Path -LiteralPath $repo)) { throw 'HOLD_WORKTREE_MISSING' }
Push-Location $repo
try {
    Write-Host '=== M3 INTEGRATION PATCH READONLY CHECK ==='
    git apply --check -- (Join-Path $pack 'candidate.patch')
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_PATCH_MISMATCH' }
    Write-Host '=== M3 STAGED TESTS ==='
    python -B -m pytest (Join-Path $candidate 'tests/test_obsidia_native_memory_intersession_m3.py') (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_runtime_integration.py') -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_INTEGRATION_TESTS' }
    Write-Host '=== M1/M2 REGRESSION ==='
    python -B -m pytest tests/test_obsidia_memory_context_m1_m2_20261114.py --basetemp=.pytest_native_memory_m3_integration_check -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M1_M2' }
    Write-Host 'DIRECT_APPLY=NONE'
    Write-Host 'KX108_AUTHORITY=UNCHANGED'
    Write-Host 'FREEZE=HOLD'
}
finally { Pop-Location }
