param([string]$Destination = "artifacts/v0.25/acquisition_work")
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path '.').Path
$destPath = Join-Path $root $Destination
New-Item -ItemType Directory -Force -Path $destPath | Out-Null
$sources = @(
  @{url='https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0198217';name='plos-marine-foodwebs.html'},
  @{url='https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.3003988';name='plos-citizen-science-foodweb.html'}
)
$results = foreach ($source in $sources) {
  $output = Join-Path $destPath $source.name
  try {
    $response = Invoke-WebRequest -Uri $source.url -TimeoutSec 45 -MaximumRedirection 4 -UseBasicParsing
    $finalUri = [Uri]$response.BaseResponse.ResponseUri
    if ($finalUri.Scheme -ne 'https' -or $finalUri.Host -ne 'journals.plos.org' -or $finalUri.UserInfo) { throw "Redirect outside exact HTTPS host allowlist: $($finalUri.Host)" }
    [IO.File]::WriteAllText($output, $response.Content, [Text.UTF8Encoding]::new($false))
    [pscustomobject]@{url=$source.url;final_url=$finalUri.AbsoluteUri;path=$output;status='STAGED';http_status=[int]$response.StatusCode;bytes=(Get-Item -LiteralPath $output).Length;sha256=(Get-FileHash -LiteralPath $output -Algorithm SHA256).Hash.ToLowerInvariant();host=$finalUri.Host}
  } catch {
    [pscustomobject]@{url=$source.url;status='BLOCKED';error=$_.Exception.Message}
  }
}
$manifest = Join-Path $destPath 'STAGING_MANIFEST.json'
$results | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $manifest -Encoding utf8
$results | Select-Object url,status,bytes,host,error | Format-Table -AutoSize
Write-Output "Manifest: $manifest"
