$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$version = '1.19.35'
$asset = "mihomo-windows-amd64-compatible-v$version.zip"
$sha256 = 'ef7dd4dfd66a3c0f89325b6a69a946ca0962f5419c2e35df70d64647cde5dc6a'
$uri = "https://github.com/MetaCubeX/mihomo/releases/download/v$version/$asset"
$licenseUri = "https://raw.githubusercontent.com/MetaCubeX/mihomo/v$version/LICENSE"
$bin = Join-Path (Split-Path -Parent $PSScriptRoot) 'bin'
New-Item -ItemType Directory -Force -Path $bin | Out-Null

$temp = Join-Path $env:TEMP ("tartarus-mihomo-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $temp | Out-Null
$archive = Join-Path $temp $asset
$extract = Join-Path $temp 'unpacked'

try {
    Write-Host "Downloading Mihomo v$version (Windows x64 compatible build)..."
    $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
    if ($null -ne $curl) {
        & $curl.Source --location --fail --silent --show-error --output $archive $uri
        if ($LASTEXITCODE -ne 0) { throw "Mihomo download failed." }
    } else {
        Invoke-WebRequest -Uri $uri -OutFile $archive -UseBasicParsing
    }

    $actual = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $sha256) {
        throw "Mihomo archive checksum mismatch: $actual"
    }

    Expand-Archive -LiteralPath $archive -DestinationPath $extract -Force
    # The official compatible Windows archive names the binary with its target
    # suffix (for example, mihomo-windows-amd64-compatible.exe), not always
    # mihomo.exe. Accept the Mihomo executable and normalize our bundled name.
    $sourceExecutables = @(
        Get-ChildItem -LiteralPath $extract -Filter '*.exe' -File -Recurse |
            Where-Object { $_.Name -match '^mihomo.*\.exe
    $licensePath = Join-Path $bin 'mihomo-LICENSE'
    if ($curl) {
        & $curl.Source --location --fail --silent --show-error --output $licensePath $licenseUri
        if ($LASTEXITCODE -ne 0) { throw "Could not download the Mihomo GPL-3.0 license." }
    } else {
        Invoke-WebRequest -Uri $licenseUri -OutFile $licensePath -UseBasicParsing
    }
    $licenseText = Get-Content -LiteralPath $licensePath -Raw
    if ($licenseText -notmatch 'GNU GENERAL PUBLIC LICENSE' -or $licenseText -notmatch 'Version 3') {
        throw "Downloaded Mihomo license file did not validate as GPL-3.0."
    }

    $versionOutput = (& (Join-Path $bin 'mihomo.exe') -v 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0 -or $versionOutput -notmatch [regex]::Escape($version)) {
        throw "Mihomo runtime validation failed: $versionOutput"
    }
    Write-Host $versionOutput.Trim()
    Write-Host "Mihomo v$version installed and checksum-verified."
} finally {
    $resolvedTemp = Get-Item -LiteralPath $temp
    $tempRoot = Get-Item -LiteralPath $env:TEMP
    if ($resolvedTemp.Parent.FullName -eq $tempRoot.FullName) {
        Remove-Item -LiteralPath $resolvedTemp.FullName -Recurse -Force
    }
}
 }
    )
    if ($sourceExecutables.Count -ne 1) {
        $found = if ($sourceExecutables.Count -eq 0) { 'none' } else {
            ($sourceExecutables | ForEach-Object { $_.FullName }) -join '; '
        }
        throw "Expected exactly one Mihomo executable in the verified archive; found $($sourceExecutables.Count): $found"
    }
    $mihomoExe = Join-Path $bin 'mihomo.exe'
    Copy-Item -LiteralPath $sourceExecutables[0].FullName -Destination $mihomoExe -Force

    $licensePath = Join-Path $bin 'mihomo-LICENSE'
    if ($curl) {
        & $curl.Source --location --fail --silent --show-error --output $licensePath $licenseUri
        if ($LASTEXITCODE -ne 0) { throw "Could not download the Mihomo GPL-3.0 license." }
    } else {
        Invoke-WebRequest -Uri $licenseUri -OutFile $licensePath -UseBasicParsing
    }
    $licenseText = Get-Content -LiteralPath $licensePath -Raw
    if ($licenseText -notmatch 'GNU GENERAL PUBLIC LICENSE' -or $licenseText -notmatch 'Version 3') {
        throw "Downloaded Mihomo license file did not validate as GPL-3.0."
    }

    $versionOutput = (& (Join-Path $bin 'mihomo.exe') -v 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0 -or $versionOutput -notmatch [regex]::Escape($version)) {
        throw "Mihomo runtime validation failed: $versionOutput"
    }
    Write-Host $versionOutput.Trim()
    Write-Host "Mihomo v$version installed and checksum-verified."
} finally {
    $resolvedTemp = Get-Item -LiteralPath $temp
    $tempRoot = Get-Item -LiteralPath $env:TEMP
    if ($resolvedTemp.Parent.FullName -eq $tempRoot.FullName) {
        Remove-Item -LiteralPath $resolvedTemp.FullName -Recurse -Force
    }
}
