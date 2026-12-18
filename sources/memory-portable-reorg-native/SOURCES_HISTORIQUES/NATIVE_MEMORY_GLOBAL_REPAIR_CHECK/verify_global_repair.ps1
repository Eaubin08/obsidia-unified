$ErrorActionPreference = 'Stop'

$repo = "$env:USERPROFILE\.codex\visualizations\2026\11\12\01a1d0f0-7d9b-75a3-ac33-e2008fcb127f\native-memory-m1"
$patch = Join-Path $PSScriptRoot 'candidate.patch'

if (!(Test-Path -LiteralPath $repo -PathType Container)) { throw 'HOLD_REPO_MISSING' }
if (!(Test-Path -LiteralPath $patch -PathType Leaf)) { throw 'HOLD_PATCH_MISSING' }

Push-Location $repo
try {
    Write-Host '=== PATCH READONLY CHECK ==='
    git apply --stat -- $patch
    git apply --check -- $patch
    if ($LASTEXITCODE -ne 0) { throw 'HOLD_PATCH_NOT_APPLICABLE' }

    Write-Host 'PATCH_CHECK=PASS'
    Write-Host 'TESTS=NOT_EXECUTED_BY_THIS_READONLY_CHECK'
    Write-Host 'REPOSITORY_MODIFICATION=NONE'
    Write-Host 'DIRECT_APPLY=NONE'
    Write-Host 'KX108_AUTHORITY=UNCHANGED'
    Write-Host 'FREEZE=HOLD'
}
finally {
    Pop-Location
}
