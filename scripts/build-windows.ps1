[CmdletBinding()]
param(
    [string]$WixPath = "wix",
    [switch]$UsePreparedEngines
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$clientRoot = Join-Path $repoRoot "windows/client"
$overlayRoot = Join-Path $repoRoot "windows/freegate"
$vpngateRoot = Join-Path $repoRoot "windows/vpngate/auto-sub"
$expectedCommit = "c0a4bd92ccc302f18914a53f304f9fbd17581f57"
$releaseRepository = "https://github.com/imanbarati/Tartarus-MultiEngine"
$upstreamRepository = "https://github.com/Floxu1/UAC-SNI-Spoofer-Windows"

if (-not (Test-Path -LiteralPath (Join-Path $clientRoot "release.ps1"))) {
    throw "Windows client source is missing. Run: git submodule update --init --recursive"
}
if (-not (Test-Path -LiteralPath (Join-Path $vpngateRoot "scripts/build_clash.py"))) {
    throw "VPN Gate Auto Sub source is missing. Run: git submodule update --init --recursive"
}

Write-Host "Applying the Tartarus Windows FreeGate integration..."
Push-Location $repoRoot
try {
    & python (Join-Path $repoRoot "scripts/apply-windows-freegate.py") --client-root $clientRoot --overlay-root $overlayRoot --vpngate-root $vpngateRoot
    if ($LASTEXITCODE -ne 0) {
        throw "Windows FreeGate overlay failed with exit code $LASTEXITCODE."
    }
} finally {
    Pop-Location
}

$actualCommit = (& git -C $clientRoot rev-parse HEAD 2>$null)
if ($LASTEXITCODE -ne 0) {
    throw "Could not read the Windows submodule revision. Initialize windows/client first."
}
$actualCommit = $actualCommit.Trim()
if ($actualCommit -ne $expectedCommit) {
    throw "Unexpected Windows source revision '$actualCommit'. Expected pinned revision '$expectedCommit'. Review and update the pin before building."
}

$configPath = Join-Path $clientRoot "uac_desktop/app_config.py"
if (-not (Test-Path -LiteralPath $configPath)) {
    throw "Windows update configuration not found: $configPath"
}
$config = [IO.File]::ReadAllText($configPath)
if ($config.Contains($upstreamRepository)) {
    $config = $config.Replace($upstreamRepository, $releaseRepository)
} elseif (-not $config.Contains($releaseRepository)) {
    throw "The upstream update URL changed unexpectedly. Review the updater configuration before packaging."
}
[IO.File]::WriteAllText($configPath, $config, [Text.UTF8Encoding]::new($false))

$env:PYTHONPATH = "$clientRoot$([IO.Path]::PathSeparator)$env:PYTHONPATH"
$versionOutput = & python -c "from uac_desktop import __version__; print(__version__)"
if ($LASTEXITCODE -ne 0 -or -not $versionOutput) {
    throw "Could not read the Windows client version."
}
$version = ($versionOutput | Select-Object -Last 1).ToString().Trim()
Write-Host "Building Tartarus MultiEngine Windows x64 from upstream $actualCommit (app version $version)."

$releaseScript = Join-Path $clientRoot "release.ps1"
$releaseArgs = @(
    "-DistRoot", (Join-Path $clientRoot "dist"),
    "-WorkRoot", (Join-Path $clientRoot "build"),
    "-OutputPath", (Join-Path $clientRoot "github_release"),
    "-WixPath", $WixPath
)
if ($UsePreparedEngines) {
    $releaseArgs += "-UsePreparedEngines"
}

Push-Location $clientRoot
try {
    & $releaseScript @releaseArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Windows release build failed with exit code $LASTEXITCODE."
    }
} finally {
    Pop-Location
}

$output = Join-Path $clientRoot "github_release"
$requiredFiles = @(
    "UAC-Spoofer-Windows-Portable.zip",
    "UAC-Spoofer-Windows-Setup.msi",
    "UAC-Spoofer-Windows-Setup.exe",
    "SHA256SUMS.txt",
    "release-manifest.json"
)
foreach ($name in $requiredFiles) {
    $file = Join-Path $output $name
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {
        throw "Release build did not produce required artifact: $file"
    }
}

Write-Host ""
Write-Host "Windows release packages are ready:"
foreach ($name in $requiredFiles) {
    $file = Join-Path $output $name
    $item = Get-Item -LiteralPath $file
    Write-Host ("  {0} ({1:N0} bytes)" -f $item.Name, $item.Length)
}
