$ErrorActionPreference = 'Stop'
$repo = "$env:USERPROFILE\.codex\visualizations\2026\11\12\01a1d0f0-7d9b-75a3-ac33-e2008fcb127f\native-memory-m1"
$pack = Split-Path -Parent $MyInvocation.MyCommand.Path
$candidate = Join-Path $pack 'candidate'
$patch = Join-Path $pack 'candidate.patch'
if (!(Test-Path -LiteralPath $repo)) { throw 'HOLD_MEMORY_WORKTREE_MISSING' }
Push-Location $repo
$oldPythonPath = $env:PYTHONPATH
try {
    Write-Host '=== M3 READONLY PATCH CHECK ==='
    git apply --check -- $patch
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_PATCH_CHECK' }
    Write-Host '=== M3 STAGED TESTS (NO APPLY) ==='
    $env:PYTHONPATH = "$candidate;$repo"
    python -B -m pytest (Join-Path $candidate 'tests\test_obsidia_native_memory_intersession_m3.py') -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_TESTS' }
    Write-Host '=== M1/M2 BASELINE ==='
    python -B -m pytest tests/test_obsidia_memory_context_m1_m2_20261114.py --basetemp=.pytest_native_memory_m3_check -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M1_M2_REGRESSION' }
    Write-Host 'M3_CANDIDATE_TESTS=PASS'
    Write-Host 'M1_M2_REGRESSION=PASS'
    Write-Host 'DIRECT_APPLY=NONE'
    Write-Host 'KX108_AUTHORITY=UNCHANGED'
    Write-Host 'FREEZE=HOLD'
}
finally {
    $env:PYTHONPATH = $oldPythonPath
    Pop-Location
}
