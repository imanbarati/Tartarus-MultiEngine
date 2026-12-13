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
    text = text.replace(anchor, replacement, 1)
    path.write_text(text, encoding="utf-8", newline="\n")


def copy_file(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise SystemExit(f"FreeGate overlay source is missing: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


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
    for name in ("__init__.py", "controller.py", "ui.py"):
        copy_file(overlay / name, package / name)
    copy_file(upstream / "scripts" / "build_clash.py", package / "build_clash.py")
    copy_file(upstream / "LICENSE", package / "LICENSE.vpngate-auto-sub")
    copy_file(overlay / "install-vpngate.ps1", client / "tools" / "install-vpngate.ps1")
    copy_file(overlay / "THIRD_PARTY_NOTICES.md", client / "docs" / "VPNGATE-THIRD-PARTY-NOTICES.md")

    ui = client / "uac_desktop" / "ui.py"
    replace_once(
        ui,
        "from .tor_ui import ENGINE_TOR, TorPanel\n",
        "from .tor_ui import ENGINE_TOR, TorPanel\nfrom .vpngate.ui import FreeGatePage\n",
        "from .vpngate.ui import FreeGatePage",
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
        "            if icon_name == \\"freegate\\":\n"
        "                button.clicked.connect(lambda _checked=False, i=self.FREEGATE_PAGE: self.show_page(i))\n"
        "            else:\n"
        "                button.clicked.connect(lambda _checked=False, i=index: self.show_page(i))\n",
        "i=self.FREEGATE_PAGE: self.show_page(i)",
    )
    replace_once(
        ui,
        "        ordered_nav = (*self.nav[:4], self.nav[self.SNI_SCANNER_PAGE], *self.nav[4:7], self.nav[self.GLOBAL_SETTINGS_PAGE],\n",
        "        ordered_nav = (*self.nav[:4], self.nav[self.SNI_SCANNER_PAGE], *self.nav[4:7], self.nav[16], self.nav[self.GLOBAL_SETTINGS_PAGE],\n",
        "self.nav[16], self.nav[self.GLOBAL_SETTINGS_PAGE]",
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
        '                "directRoutingPage")):\n',
        '                "directRoutingPage", "freegatePage")):\n',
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
        '        if icon in ("home", "activity", "headphones", "shield", "settings"):\n',
        'if icon == "freegate":',
    )
    replace_once(
        ui,
        "            active = index == page_index and not button.isHidden()\n",
        "            active = (index == page_index or (index == 16 and page_index == self.FREEGATE_PAGE)) and not button.isHidden()\n",
        "page_index == self.FREEGATE_PAGE",
    )
    replace_once(
        ui,
        "    def shutdown(self):\n        if self._closing:\n            return\n        self._closing = True\n",
        "    def shutdown(self):\n        if self._closing:\n            return\n        self._closing = True\n"
        "        freegate = getattr(self, \\"freegate_page\\", None)\n"
        "        if freegate is not None:\n"
        "            try:\n"
        "                freegate.shutdown()\n"
        "            except Exception as exc:\n"
        "                self._pending_file_log_lines.append(f\\"FreeGate shutdown recovery pending: {exc}\\")\n",
        "freegate.shutdown()",
    )

    spec = client / "UAC-Spoofer-Desktop.spec"
    replace_once(
        spec,
        "    ('bin/geosite.dat', 'bin'),\n",
        "    ('bin/geosite.dat', 'bin'),\n"
        "    ('bin/mihomo.exe', 'bin'),\n"
        "    ('bin/mihomo-LICENSE', 'licenses/mihomo'),\n",
        "('bin/mihomo.exe', 'bin')",
    )

    build = client / "build.ps1"
    replace_once(
        build,
        "if (-not $UsePreparedEngines) {\n"
        "    Write-Host \\"Preparing network engines...\\"\n"
        "    & .\\\\install-engine.ps1\n"
        "}\n",
        "if (-not $UsePreparedEngines) {\n"
        "    Write-Host \\"Preparing network engines...\\"\n"
        "    & .\\\\install-engine.ps1\n"
        "}\n"
        "& .\\\\tools\\\\install-vpngate.ps1\n"
        "if ($LASTEXITCODE -ne 0) { throw 'VPN Gate runtime preparation failed.' }\n",
        "tools\\\\install-vpngate.ps1",
    )

    packager = client / "tools" / "prepare_github_release.py"
    replace_once(
        packager,
        '    Path("_internal/bin/geosite.dat"),\n',
        '    Path("_internal/bin/geosite.dat"),\n'
        '    Path("_internal/bin/mihomo.exe"),\n'
        '    Path("_internal/licenses/mihomo/mihomo-LICENSE"),\n',
        'Path("_internal/bin/mihomo.exe")',
    )
    replace_once(
        packager,
        '    copy_item(ROOT / "bin" / "sing-box-LICENSE", licenses / "sing-box-LICENSE.txt")\n',
        '    copy_item(ROOT / "bin" / "sing-box-LICENSE", licenses / "sing-box-LICENSE.txt")\n'
        '    copy_item(ROOT / "bin" / "mihomo-LICENSE", licenses / "Mihomo-GPL-3.0.txt")\n',
        'Mihomo-GPL-3.0.txt',
    )

    print("Windows FreeGate overlay applied.")
    print("Bundled engine: VPN Gate volunteer feed + Mihomo/OpenVPN (not native SoftEther).")


if __name__ == "__main__":
    main()
