[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Version,
    [string]$Destination = (Join-Path $PSScriptRoot '..\vendors\spvpn\release-assets')
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$manifestPath = Join-Path $root 'docs\UPSTREAM-RELEASES.json'
if (-not (Test-Path -LiteralPath $manifestPath)) {
    throw "Missing upstream release manifest: $manifestPath"
}
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$release = $manifest.spvpn.releases | Where-Object { $_.tag -eq $Version } | Select-Object -First 1
if ($null -eq $release) {
    $available = ($manifest.spvpn.releases | ForEach-Object { $_.tag }) -join ', '
    throw "Unknown SpVPN release '$Version'. Available tags: $available"
}

$target = Join-Path $Destination $Version
New-Item -ItemType Directory -Force -Path $target | Out-Null
foreach ($asset in $release.assets) {
    $out = Join-Path $target $asset.name
    Write-Host "Downloading $($asset.name)..."
    Invoke-WebRequest -Uri $asset.url -OutFile $out
    $actual = (Get-FileHash -LiteralPath $out -Algorithm SHA256).Hash.ToLowerInvariant()
    $expected = ($asset.sha256 -replace '^sha256:', '').ToLowerInvariant()
    if ($actual -ne $expected) {
        Remove-Item -LiteralPath $out -Force
        throw "SHA-256 mismatch for $($asset.name): $actual (expected $expected)"
    }
    Write-Host "Verified $($asset.name) ($actual)"
}
Write-Host "SpVPN $Version assets downloaded and verified in $target"
