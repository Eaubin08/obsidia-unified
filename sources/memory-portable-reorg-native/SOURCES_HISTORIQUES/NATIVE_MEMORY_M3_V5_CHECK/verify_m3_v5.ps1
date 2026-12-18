$ErrorActionPreference = 'Stop'
$repo = "$env:USERPROFILE\.codex\visualizations\2026\11\12\01a1d0f0-7d9b-75a3-ac33-e2008fcb127f\native-memory-m1"
$pack = Split-Path -Parent $MyInvocation.MyCommand.Path
$candidate = Join-Path $pack 'candidate'
if (!(Test-Path -LiteralPath $repo)) { throw 'HOLD_WORKTREE_MISSING' }
Push-Location $repo
try {
    Write-Host '=== M3 V5 CUMULATIVE PATCH READONLY CHECK ==='
    git apply --check -- (Join-Path $pack 'candidate.patch')
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_V5_PATCH_MISMATCH' }
    Write-Host 'M3_V5_PATCH_CHECK=PASS'

    Write-Host '=== M3 V5 COGNITIVE + FIVE PRIOR SUITES ==='
    python -B -m pytest `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_intersession_m3.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_runtime_integration.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_live_wiring_v2.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_scope_policy_v3.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_http_boundary_v4.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_cognitive_v5.py') `
        -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_V5_TESTS' }

    Write-Host '=== M1/M2 BASELINE (WORKTREE-CONFINED) ==='
    $temp = Join-Path $repo ('.pytest_m3_v5_' + [guid]::NewGuid().ToString('N'))
    python -B -m pytest tests/test_obsidia_memory_context_m1_m2_20261114.py `
        "--basetemp=$temp" -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M1_M2_REGRESSION' }

    Write-Host 'M3_V5_TESTS_EXIT=PASS'
    Write-Host 'M1_M2_REGRESSION_EXIT=PASS'
    Write-Host 'FULL_BRODY_API_E2E=NOT_PROVEN'
    Write-Host 'ORIGINAL_REPOSITORY_MODIFICATION=NONE'
    Write-Host 'DIRECT_APPLY=NONE'
    Write-Host 'KX108_AUTHORITY=UNCHANGED'
    Write-Host 'FREEZE=HOLD'
}
finally { Pop-Location }
