# EXPORT DU PC FIXE VERS OBSIDIA_UNIFIED - LECTURE SEULE.
# Sans option : affiche seulement le PLAN (dépôts, paquets X138, tailles, espace libre) et n'écrit rien.
# Avec -Go    : crée UN dossier de sortie (sync_AAAAMMJJ_HHMM) contenant :
#   bundles/<depot>_all.bundle   un bundle complet par dépôt Git concerné (vérifié)
#   worktrees/<nom>/             pour chaque worktree : HEAD.bundle, tracked.patch, untracked.zip, HEAD.txt
#   x138/<dossier>.zip           chaque dossier dont le nom contient X138
#   MANIFEST.tsv                 chemin, taille, SHA-256 de chaque fichier produit
# Ne modifie, ne supprime, ne déplace et n'envoie RIEN. Aucun mot de passe ni jeton n'est lu.
# Usage :  .\EXPORT_FIXE_FOR_UNIFIED.ps1          (plan)
#          .\EXPORT_FIXE_FOR_UNIFIED.ps1 -Go      (export)
param(
  [switch]$Go,
  [string[]]$Roots = @("$env:USERPROFILE\Desktop", "$env:USERPROFILE\Documents", "$env:USERPROFILE\Downloads"),
  [string]$OutRoot = "$env:USERPROFILE\ObsidiaP1Backups_FIXE",
  [int]$MaxUntrackedMB = 50
)
$ErrorActionPreference = "Continue"
Add-Type -AssemblyName System.IO.Compression.FileSystem
$interest = 'obsidia-brody-LLm|brody-world-physique|obsidia-obsidure|obsidia-x108-proofs|obsidia-router|Jarvis-iron|obsidia-gps-defense|universal-world-graph|monde-obsidia|obsidia-studio'
$skipDirs = '\\(node_modules|\.venv|venv|site-packages|__pycache__)(\\|$)'
function Clean-Url($u) { $u -replace '://[^@/\s]+@', '://' }
function Size-Of($p) { (Get-ChildItem -LiteralPath $p -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum }
function Mo($b) { [math]::Round($b / 1MB, 1) }

# 1. Dépôts Git
$found = foreach ($root in ($Roots | Where-Object { Test-Path $_ })) {
  Get-ChildItem -Path $root -Force -Recurse -Depth 5 -Filter ".git" -ErrorAction SilentlyContinue | ForEach-Object {
    $r = if ($_.PSIsContainer) { $_.Parent.FullName } else { $_.DirectoryName }
    if ($r -notmatch $skipDirs) { $r }
  }
}
$repos = @()
foreach ($r in ($found | Sort-Object -Unique)) {
  $origin = Clean-Url ((git -C $r remote get-url origin 2>$null) -join "")
  if ($origin -notmatch $interest) { continue }
  $common = (git -C $r rev-parse --path-format=absolute --git-common-dir 2>$null) -join ""
  if (-not $common) { $c = (git -C $r rev-parse --git-common-dir 2>$null) -join ""; $common = [System.IO.Path]::GetFullPath((Join-Path $r $c)) }
  $repos += [pscustomobject]@{ Path = $r; Origin = $origin; Common = $common.TrimEnd('\','/'); Branch = ((git -C $r branch --show-current 2>$null) -join ""); Head = ((git -C $r rev-parse HEAD 2>$null) -join ""); Dirty = @(git -C $r status --porcelain -uno 2>$null).Count }
}
$groups = $repos | Group-Object Common

# 2. Dossiers X138 (les plus hauts seulement)
$x138 = @()
foreach ($root in ($Roots | Where-Object { Test-Path $_ })) {
  Get-ChildItem -Path $root -Directory -Force -Recurse -Depth 3 -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'X138' -and $_.FullName -notmatch $skipDirs } | ForEach-Object {
    $p = $_.FullName
    if (-not ($x138 | Where-Object { $p.StartsWith($_.FullName + "\") })) { $x138 += $_ }
  }
}

Write-Host "=== PLAN (rien n'est écrit sans -Go) ==="
Write-Host ("Dépôts Git concernés : {0} dossier(s) de travail, {1} base(s) Git distincte(s)" -f $repos.Count, $groups.Count)
foreach ($g in $groups) {
  $kb = 0; $cnt = git -C $g.Group[0].Path count-objects -v 2>$null
  foreach ($l in $cnt) { if ($l -match '^(size|size-pack): (\d+)') { $kb += [int]$Matches[2] } }
  Write-Host ("  {0,8} Mo  {1}  ({2} worktree(s), dont {3} avec modifications)" -f (Mo ($kb * 1KB)), ($g.Group[0].Origin), $g.Count, (@($g.Group | Where-Object { $_.Dirty -gt 0 }).Count))
}
$x138Size = 0
Write-Host ("Dossiers X138 : {0}" -f $x138.Count)
foreach ($d in $x138) { $s = Size-Of $d.FullName; $x138Size += $s; Write-Host ("  {0,8} Mo  {1}" -f (Mo $s), $d.FullName) }
$drive = Split-Path -Qualifier $OutRoot
$free = (Get-PSDrive ($drive.TrimEnd(':')) -ErrorAction SilentlyContinue).Free
Write-Host ("X138 à emballer : {0} Mo ; espace libre sur {1} : {2} Mo" -f (Mo $x138Size), $drive, (Mo $free))
if (-not $Go) { Write-Host "`nPour exporter : relancer avec -Go (sortie : $OutRoot\sync_<date>)"; return }
if ($free -and $free -lt (2 * $x138Size)) { Write-Host "ARRET : espace libre insuffisant (il faut au moins 2 fois la taille X138)."; return }

# 3. Export
$Out = Join-Path $OutRoot ("sync_{0}" -f (Get-Date -Format "yyyyMMdd_HHmm"))
New-Item -ItemType Directory -Force -Path (Join-Path $Out "bundles"), (Join-Path $Out "worktrees"), (Join-Path $Out "x138") | Out-Null
$log = New-Object System.Collections.Generic.List[string]
foreach ($g in $groups) {
  $name = (Split-Path $g.Group[0].Path -Leaf) -replace '[^A-Za-z0-9._-]', '_'
  $b = Join-Path $Out ("bundles\{0}_all.bundle" -f $name)
  git -C $g.Group[0].Path bundle create $b --all 2>$null | Out-Null
  $v = (git -C $g.Group[0].Path bundle verify $b 2>&1) -join " "
  $log.Add(("bundle`t{0}`t{1}`tverify={2}" -f $name, $g.Group[0].Common, ($(if ($LASTEXITCODE -eq 0) { "OK" } else { "ECHEC" }))))
  foreach ($w in $g.Group) {
    $wn = ($w.Path -replace '^.*\\(Desktop|Documents|Downloads)\\', '') -replace '[\\/:*?"<>|]', '_'
    $wd = Join-Path $Out "worktrees\$wn"; New-Item -ItemType Directory -Force -Path $wd | Out-Null
    ("branche={0}`ncommit={1}`ndepot={2}`ngit-dir-commun={3}" -f $w.Branch, $w.Head, $w.Path, $w.Common) | Set-Content (Join-Path $wd "HEAD.txt") -Encoding UTF8
    git -C $w.Path bundle create (Join-Path $wd "HEAD.bundle") HEAD 2>$null | Out-Null
    if ($w.Dirty -gt 0) { git -C $w.Path diff HEAD --binary 2>$null | Set-Content (Join-Path $wd "tracked.patch") -Encoding Byte }
    $un = @(git -C $w.Path ls-files --others --exclude-standard 2>$null | Where-Object { $_ -notmatch 'node_modules|\.venv|__pycache__' })
    if ($un.Count -gt 0) {
      $zp = Join-Path $wd "untracked.zip"; $zip = [System.IO.Compression.ZipFile]::Open($zp, 'Create'); $skipped = @()
      foreach ($f in $un) { $full = Join-Path $w.Path $f; if ((Test-Path $full -PathType Leaf) -and ((Get-Item $full).Length -le $MaxUntrackedMB * 1MB)) { [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $full, ($f -replace '\\', '/')) } else { $skipped += $f } }
      $zip.Dispose(); if ($skipped.Count) { $skipped | Set-Content (Join-Path $wd "skipped.txt") -Encoding UTF8 }
    }
  }
}
foreach ($d in $x138) {
  $zn = (($d.FullName -replace '^.*\\(Desktop|Documents|Downloads)\\', '') -replace '[\\/:*?"<>|]', '_') + ".zip"
  [System.IO.Compression.ZipFile]::CreateFromDirectory($d.FullName, (Join-Path $Out "x138\$zn"), [System.IO.Compression.CompressionLevel]::Optimal, $true)
  $log.Add("x138`t$zn`t$($d.FullName)")
}
# 4. Manifeste d'empreintes
$rows = Get-ChildItem -Path $Out -Recurse -File | ForEach-Object { "{0}`t{1}`t{2}" -f ($_.FullName.Substring($Out.Length + 1)), $_.Length, (Get-FileHash $_.FullName -Algorithm SHA256).Hash }
$rows | Set-Content (Join-Path $Out "MANIFEST.tsv") -Encoding UTF8
$log | Set-Content (Join-Path $Out "JOURNAL.txt") -Encoding UTF8
Write-Host ("`nExport terminé : {0}  ({1} Mo, {2} fichiers)" -f $Out, (Mo (Size-Of $Out)), $rows.Count)
Write-Host "Rapportez ce dossier sur le portable (clé USB, cloud), puis : python tools\import_fixe_sync.py <dossier>"
