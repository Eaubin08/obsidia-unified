param([string]$Destination = "artifacts/v0.24/acquisition_work")
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path '.').Path
$destPath = Join-Path $root $Destination
New-Item -ItemType Directory -Force -Path $destPath | Out-Null
$allowHosts = @('www.usgs.gov','science.nasa.gov','www.nist.gov','docs.sympy.org','numpy.org','docs.python.org','journals.plos.org')
$sources = @(
  @{url='https://www.usgs.gov/special-topics/water-science-school/science/water-cycle';name='usgs-water-cycle.html'},
  @{url='https://science.nasa.gov/earth/earth-observatory/the-water-cycle/';name='nasa-water-cycle.html'},
  @{url='https://www.nist.gov/pml/owm/metric-si/si-units';name='nist-si-units.html'},
  @{url='https://www.nist.gov/pml/special-publication-330';name='nist-sp330.html'},
  @{url='https://docs.sympy.org/latest/tutorials/intro-tutorial/calculus.html';name='sympy-calculus.html'},
  @{url='https://numpy.org/doc/stable/user/absolute_beginners.html';name='numpy-intro.html'},
  @{url='https://docs.python.org/3/tutorial/datastructures.html';name='python-data-structures.html'},
  @{url='https://docs.python.org/3/library/graphlib.html';name='python-graphlib.html'},
  @{url='https://journals.plos.org/ecosystems/article?id=10.1371/journal.pesy.0000017';name='plos-ecosystem-licensing.html'}
)
$results = foreach ($source in $sources) {
  $output = Join-Path $destPath $source.name
  try {
    $response = Invoke-WebRequest -Uri $source.url -TimeoutSec 30 -MaximumRedirection 5 -UseBasicParsing
    $finalUri = [Uri]$response.BaseResponse.ResponseUri
    if ($finalUri.Scheme -ne 'https' -or $finalUri.UserInfo -or $finalUri.Host -notin $allowHosts) { throw "Redirect destination is outside the exact HTTPS host allowlist: $($finalUri.Host)" }
    [IO.File]::WriteAllText($output, $response.Content, [Text.UTF8Encoding]::new($false))
    [pscustomobject]@{url=$source.url;final_url=$finalUri.AbsoluteUri;path=$output;status='STAGED';http_status=[int]$response.StatusCode;bytes=(Get-Item -LiteralPath $output).Length;sha256=(Get-FileHash -LiteralPath $output -Algorithm SHA256).Hash.ToLowerInvariant();host=$finalUri.Host}
  } catch {
    if (Test-Path -LiteralPath $output) { Remove-Item -LiteralPath $output -Force }
    [pscustomobject]@{url=$source.url;status='BLOCKED';error=$_.Exception.Message}
  }
}
$manifest = Join-Path $destPath 'STAGING_MANIFEST.json'
$results | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $manifest -Encoding utf8
$results | Select-Object url,status,bytes,host,error | Format-Table -AutoSize
Write-Output "Manifest: $manifest"
