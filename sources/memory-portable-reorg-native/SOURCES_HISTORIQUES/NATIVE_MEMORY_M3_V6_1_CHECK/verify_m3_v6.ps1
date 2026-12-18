$ErrorActionPreference = 'Stop'
$repo = "$env:USERPROFILE\.codex\visualizations\2026\11\12\01a1d0f0-7d9b-75a3-ac33-e2008fcb127f\native-memory-m1"
$pack = Split-Path -Parent $MyInvocation.MyCommand.Path
$candidate = Join-Path $pack 'candidate'
if (!(Test-Path -LiteralPath $repo)) { throw 'HOLD_WORKTREE_MISSING' }
$temp = Join-Path $repo ('.pytest_m3_v6_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $temp -ErrorAction Stop | Out-Null
Push-Location $repo
try {
    Write-Host '=== M3 V6 CUMULATIVE READONLY PATCH CHECK ==='
    git apply --check -- (Join-Path $pack 'candidate.patch')
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_V6_PATCH_CHECK' }
    Write-Host 'M3_V6_PATCH_CHECK=PASS'

    Write-Host '=== REAL FULL BRODY HTTP A TO B, REVOCATION, KX108 ==='
    python -B -m pytest `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_real_http_v6.py') `
        "--basetemp=$(Join-Path $temp 'full_http')" -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_V6_FULL_HTTP_NOT_PROVEN' }
    Write-Host 'M3_V6_REAL_HTTP=PASS'

    Write-Host '=== COMPLETE M3 V1-V6 REGRESSION ==='
    python -B -m pytest `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_intersession_m3.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_runtime_integration.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_live_wiring_v2.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_scope_policy_v3.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_http_boundary_v4.py') `
        (Join-Path $candidate 'tests/test_obsidia_native_memory_m3_cognitive_v5.py') `
        "--basetemp=$(Join-Path $temp 'm3_regression')" -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M3_V6_REGRESSION' }
    Write-Host 'M3_V6_REGRESSION=PASS'

    Write-Host '=== M1/M2 BASELINE ==='
    python -B -m pytest tests/test_obsidia_memory_context_m1_m2_20261114.py `
        "--basetemp=$(Join-Path $temp 'm1_m2')" -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_M1_M2_REGRESSION' }
    Write-Host 'M1_M2_REGRESSION=PASS'

    Write-Host 'M3_V6_BRODY_CHAT_ROUTE_E2E=PASS'
    Write-Host 'FULL_PRODUCTION_APP_E2E=NOT_PROVEN'
    Write-Host 'DIRECT_APPLY=NONE'
    Write-Host 'KX108_AUTHORITY=UNCHANGED'
    Write-Host 'FREEZE=HOLD'
}
finally {
    Pop-Location
    if (Test-Path -LiteralPath $temp) {
        Remove-Item -LiteralPath $temp -Recurse -Force
    }
}
