from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def replace_once(path: Path, anchor: str, replacement: str, marker: str) -> None:
    text = path.read_text(encoding="utf-8-sig")
    if marker in text:
        return
    count = text.count(anchor)
    if count != 1:
        raise SystemExit(
            f"FreeGate overlay expected one patch point in {path}, found {count}: {anchor[:100]!r}"
        )
    path.write_text(text.replace(anchor, replacement, 1), encoding="utf-8", newline="\n")


def copy_file(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise SystemExit(f"FreeGate overlay source is missing: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def write_build_script(client: Path) -> None:
    content = r'''[CmdletBinding()]
param(
    [string]$DistRoot = (Join-Path $PSScriptRoot 'dist'),
    [string]$WorkRoot = (Join-Path $PSScriptRoot 'build'),
    [switch]$UsePreparedEngines
)

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# Resolve defaults explicitly. A blank argument must never collapse the
# following PyInstaller --distpath argument in PowerShell's native binder.
if ([string]::IsNullOrWhiteSpace($DistRoot)) {
    $DistRoot = Join-Path $PSScriptRoot 'dist'
}
if ([string]::IsNullOrWhiteSpace($WorkRoot)) {
    $WorkRoot = Join-Path $PSScriptRoot 'build'
}
$DistRoot = [IO.Path]::GetFullPath($DistRoot)
$WorkRoot = [IO.Path]::GetFullPath($WorkRoot)
[IO.Directory]::CreateDirectory($DistRoot) | Out-Null
[IO.Directory]::CreateDirectory($WorkRoot) | Out-Null
$distDir = Join-Path $DistRoot 'UAC-Spoofer-Desktop'

Write-Host "Installing Python requirements..."
python -m pip install -r .\requirements.txt 'Pillow>=10,<13'
if ($LASTEXITCODE -ne 0) {
    throw "pip failed with exit code $LASTEXITCODE"
}

Write-Host "Running VPN Gate integration regression tests..."
python -m unittest uac_desktop.vpngate.test_controller uac_desktop.vpngate.test_softether
if ($LASTEXITCODE -ne 0) {
    throw "VPN Gate / SoftEther controller tests failed with exit code $LASTEXITCODE"
}

if (-not $UsePreparedEngines) {
    Write-Host "Preparing network engines..."
    & .\install-engine.ps1
    if ($LASTEXITCODE -ne 0) { throw "Engine preparation failed with exit code $LASTEXITCODE" }
}

Write-Host "Preparing and verifying Tor Expert Bundle..."
python -c "from uac_desktop.tor.binaries import main; raise SystemExit(main())" --bundled
if ($LASTEXITCODE -ne 0) {
    throw 'Tor Expert Bundle preparation failed.'
}

Write-Host "Preparing checksum-pinned Mihomo VPN Gate runtime..."
& .\tools\install-vpngate.ps1
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath .\bin\mihomo.exe)) {
    throw 'VPN Gate / Mihomo runtime preparation failed.'
}

Write-Host "Building application..."
$pyInstallerArgs = @(
    '-m', 'PyInstaller',
    '--noconfirm',
    '--clean',
    '--distpath', $DistRoot,
    '--workpath', $WorkRoot,
    '.\UAC-Spoofer-Desktop.spec'
)
if ([string]::IsNullOrWhiteSpace($pyInstallerArgs[5])) {
    throw 'PyInstaller output directory is blank; refusing to run an invalid build.'
}
& python @pyInstallerArgs
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

$exe = Join-Path $distDir 'UAC-Spoofer-Desktop.exe'
if (-not (Test-Path -LiteralPath $exe)) {
    throw "Build finished without producing $exe"
}

Write-Host "Building the standalone update worker..."
$workerArgs = @(
    '-m', 'PyInstaller',
    '--noconfirm',
    '--clean',
    '--onefile',
    '--windowed',
    '--noupx',
    '--name', 'UAC-Update',
    '--paths', $PSScriptRoot,
    '--distpath', $distDir,
    '--workpath', $WorkRoot,
    '--specpath', $WorkRoot,
    (Join-Path $PSScriptRoot 'tools\update_worker.py')
)
& python @workerArgs
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath (Join-Path $distDir 'UAC-Update.exe'))) {
    throw 'The update worker build failed.'
}

Write-Host ""
Write-Host "Build ready: $exe"
'''
    (client / "build.ps1").write_text(content, encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--client-root", type=Path, required=True)
    parser.add_argument("--overlay-root", type=Path, required=True)
    parser.add_argument("--vpngate-root", type=Path, required=True)
    args = parser.parse_args()

    client = args.client_root.resolve()
    overlay = args.overlay_root.resolve()
    upstream = args.vpngate_root.resolve()
    if not (client / "uac_desktop" / "ui.py").is_file():
        raise SystemExit("Pinned Windows client source is not initialized.")
    if not (upstream / "scripts" / "build_clash.py").is_file():
        raise SystemExit("Initialize the vpngate/auto-sub submodule before building.")

    package = client / "uac_desktop" / "vpngate"
    package.mkdir(parents=True, exist_ok=True)
    for name in ("__init__.py", "controller.py", "softether.py", "ui.py", "test_controller.py", "test_softether.py"):
        copy_file(overlay / name, package / name)
    copy_file(upstream / "scripts" / "build_clash.py", package / "build_clash.py")
    copy_file(upstream / "LICENSE", package / "LICENSE.vpngate-auto-sub")
    copy_file(overlay / "install-vpngate.ps1", client / "tools" / "install-vpngate.ps1")
    copy_file(overlay / "THIRD_PARTY_NOTICES.md", client / "docs" / "VPNGATE-THIRD-PARTY-NOTICES.md")

    ui = client / "uac_desktop" / "ui.py"
    replace_once(
        packager,
        '    copy_item(ROOT / "bin" / "LICENSE", licenses / "Xray-LICENSE.txt")\n',
        '    copy_item(ROOT / "bin" / "LICENSE", licenses / "Xray-LICENSE.txt")\n'
        '    copy_item(ROOT / "bin" / "mihomo-LICENSE", licenses / "Mihomo-GPL-3.0.txt")\n'
        '    copy_item(ROOT / "uac_desktop" / "vpngate" / "LICENSE.vpngate-auto-sub", licenses / "VPNGate-Auto-Sub-MIT.txt")\n',
        'VPNGate-Auto-Sub-MIT.txt',
    )
    replace_once(
        ui,
        "    DIRECT_ROUTING_PAGE = 16\n",
        "    DIRECT_ROUTING_PAGE = 16\n    FREEGATE_PAGE = 17\n",
        "    FREEGATE_PAGE = 17",
    )
    replace_once(
        ui,
        '            ("engine-sni-scanner", "اسکنر SNI", "SNI Scanner"),\n',
        '            ("engine-sni-scanner", "اسکنر SNI", "SNI Scanner"),\n'
        '            ("freegate", "فری‌گیت", "FreeGate"),\n',
        '("freegate", "فری‌گیت", "FreeGate")',
    )
    replace_once(
        ui,
        "            button.clicked.connect(lambda _, i=index: self.show_page(i))\n",
        "            if icon_name == 'freegate':\n"
        "                button.clicked.connect(lambda _checked=False: self.show_page(self.FREEGATE_PAGE))\n"
        "            else:\n"
        "                button.clicked.connect(lambda _checked=False, i=index: self.show_page(i))\n",
        "self.FREEGATE_PAGE))",
    )
    replace_once(
        ui,
        "        ordered_nav = (*self.nav[:4], self.nav[self.SNI_SCANNER_PAGE], *self.nav[4:7], self.nav[self.GLOBAL_SETTINGS_PAGE],\n",
        "        ordered_nav = (*self.nav[:4], self.nav[self.SNI_SCANNER_PAGE], *self.nav[4:7], self.nav[-1], self.nav[self.GLOBAL_SETTINGS_PAGE],\n",
        "self.nav[-1], self.nav[self.GLOBAL_SETTINGS_PAGE]",
    )
    replace_once(
        ui,
        "        self.direct_routing_view = SharedDirectRoutingView(self)\n"
        "        self.sni_scanner_page = SniScannerView(self)\n"
        "        pages.extend((self.global_settings_page, self.pow_controller.build_settings_page(),\n",
        "        self.direct_routing_view = SharedDirectRoutingView(self)\n"
        "        self.sni_scanner_page = SniScannerView(self)\n"
        "        self.freegate_page = FreeGatePage(self)\n"
        "        self.freegate_active = False\n"
        "        pages.extend((self.global_settings_page, self.pow_controller.build_settings_page(),\n",
        "self.freegate_page = FreeGatePage(self)",
    )
    replace_once(
        ui,
        "                      self.sni_scanner_page, self.direct_routing_view))\n",
        "                      self.sni_scanner_page, self.direct_routing_view, self.freegate_page))\n",
        "self.sni_scanner_page, self.direct_routing_view, self.freegate_page",
    )
    replace_once(
        ui,
        '"directRoutingPage")):',
        '"directRoutingPage", "freegatePage")):',
        '"directRoutingPage", "freegatePage"',
    )
    replace_once(
        ui,
        '        requested = self.nav[index].property("iconName") if 0 <= index < len(self.nav) else "home"\n',
        '        requested = "freegate" if index == self.FREEGATE_PAGE else (self.nav[index].property("iconName") if 0 <= index < len(self.nav) else "home")\n',
        'requested = "freegate" if index == self.FREEGATE_PAGE',
    )
    replace_once(
        ui,
        '        if icon in ("home", "activity", "headphones", "shield", "settings"):\n',
        '        if icon == "freegate":\n'
        '            return True\n'
        '        if getattr(self, "freegate_active", False):\n'
        '            return icon in ("home", "activity", "freegate")\n'
        '        if icon in ("home", "activity", "headphones", "shield", "settings"):\n',
        'if getattr(self, "freegate_active", False):',
    )
    replace_once(
        ui,
        "            active = index == page_index and not button.isHidden()\n",
        "            active = (index == page_index or (button.property('iconName') == 'freegate' and page_index == self.FREEGATE_PAGE)) and not button.isHidden()\n",
        "page_index == self.FREEGATE_PAGE",
    )
    replace_once(
        ui,
        "    def shutdown(self):\n        if self._closing:\n            return\n        self._closing = True\n",
        "    def shutdown(self):\n"
        "        if self._closing:\n"
        "            return\n"
        "        self._closing = True\n"
        "        freegate = getattr(self, 'freegate_page', None)\n"
        "        if freegate is not None:\n"
        "            try:\n"
        "                freegate.shutdown()\n"
        "            except Exception as exc:\n"
        "                self._pending_file_log_lines.append('FreeGate shutdown recovery pending: ' + str(exc))\n",
        "freegate.shutdown()",
    )

    spec = client / "UAC-Spoofer-Desktop.spec"
    replace_once(
        spec,
        "    ('bin/geosite.dat', 'bin'),\n",
        "    ('bin/geosite.dat', 'bin'),\n"
        "    ('bin/mihomo.exe', 'bin'),\n"
        "    ('bin/mihomo-LICENSE', 'licenses/mihomo'),\n"
        "    ('uac_desktop/vpngate/LICENSE.vpngate-auto-sub', 'licenses/vpngate'),\n"
        "    ('docs/VPNGATE-THIRD-PARTY-NOTICES.md', 'licenses/vpngate'),\n",
        "('bin/mihomo.exe', 'bin')",
    )

    packager = client / "tools" / "prepare_github_release.py"
    replace_once(
        packager,
        '    Path("_internal/bin/geosite.dat"),\n',
        '    Path("_internal/bin/geosite.dat"),\n'
        '    Path("_internal/bin/mihomo.exe"),\n'
        '    Path("_internal/licenses/mihomo/mihomo-LICENSE"),\n'
        '    Path("_internal/licenses/vpngate/LICENSE.vpngate-auto-sub"),\n'
        '    Path("_internal/licenses/vpngate/VPNGATE-THIRD-PARTY-NOTICES.md"),\n',
        'Path("_internal/bin/mihomo.exe")',
    )
    replace_once(
        packager,
        '    copy_item(ROOT / "bin" / "sing-box-LICENSE", licenses / "sing-box-LICENSE.txt")\n',
        '    copy_item(ROOT / "bin" / "sing-box-LICENSE", licenses / "sing-box-LICENSE.txt")\n'
        '    copy_item(ROOT / "bin" / "mihomo-LICENSE", licenses / "Mihomo-GPL-3.0.txt")\n'
        '    copy_item(ROOT / "uac_desktop" / "vpngate" / "LICENSE.vpngate-auto-sub", licenses / "VPNGate-Auto-Sub-MIT.txt")\n',
        'VPNGate-Auto-Sub-MIT.txt',
    )

    write_build_script(client)
    print("Windows FreeGate overlay applied.")
    print("Included VPN Gate Auto Sub, native SoftEther and OpenVPN/Mihomo fallback.")


if __name__ == "__main__":
    main()
