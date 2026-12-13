from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from uac_desktop.vpngate import controller as controller_module
from uac_desktop.vpngate.controller import FreeGateController, FreeGateError


class _FakeWindowsProxy:
    def __init__(self):
        self.has_pending_restore = False
        self.bound = None
        self.restored = False

    def bind_session(self, socks_port, http_port, *, enabled, tun):
        self.bound = (socks_port, http_port, enabled, tun)

    def restore_session(self):
        self.restored = True
        self.has_pending_restore = False


class FreeGateControllerTests(TestCase):
    def make_controller(self, root: Path) -> FreeGateController:
        with patch.object(controller_module, "DATA_DIR", root):
            return FreeGateController(_FakeWindowsProxy())

    def test_country_codes_are_normalized_and_deduplicated(self):
        self.assertEqual(
            "JP,KR,SE",
            FreeGateController.normalize_countries(" jp,KR,jp, se "),
        )

    def test_empty_or_malformed_country_selection_is_rejected(self):
        for value in ("", "JP,,", "Japan", "JPN", "JP;KR"):
            with self.subTest(value=value):
                with self.assertRaises(FreeGateError):
                    FreeGateController.normalize_countries(value)

    def test_generated_mihomo_yaml_is_parsed_without_proxy_groups(self):
        config = """mixed-port: 7890
proxies:
  - name: "JP-01-volunteer"
    type: openvpn
    server: 203.0.113.10
    port: 443
    username: "vpn"
  - name: "KR-01-volunteer"
    type: openvpn
    server: 198.51.100.20
    port: 1194
proxy-groups:
  - name: "Auto"
    type: url-test
    proxies:
      - "JP-01-volunteer"
"""
        rows = FreeGateController._parse_proxy_rows(config)
        self.assertEqual(
            [
                {"name": "JP-01-volunteer", "server": "203.0.113.10", "port": "443"},
                {"name": "KR-01-volunteer", "server": "198.51.100.20", "port": "1194"},
            ],
            rows,
        )

    def test_refresh_uses_generator_and_restores_process_arguments(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            proxy = _FakeWindowsProxy()
            with patch.object(controller_module, "DATA_DIR", root):
                controller = FreeGateController(proxy)

            def fake_main():
                controller.config_path.parent.mkdir(parents=True, exist_ok=True)
                controller.config_path.write_text(
                    'mixed-port: 7890\\nproxies:\\n'
                    '  - name: "JP-01-volunteer"\\n'
                    '    type: openvpn\\n'
                    '    server: 203.0.113.10\\n'
                    '    port: 443\\n'
                    'proxy-groups:\\n'
                    '  - name: "Auto"\\n',
                    encoding="utf-8",
                )
                print(json.dumps({"country": "JP,KR", "pool": {"total": 1}}))
                return 0

            original_argv = list(sys.argv)
            with patch.object(controller_module.build_clash, "main", side_effect=fake_main):
                result = controller.refresh("JP,KR")

            self.assertEqual(original_argv, sys.argv)
            self.assertEqual(1, result["summary"]["pool"]["total"])
            self.assertEqual("JP-01-volunteer", result["servers"][0]["name"])
            self.assertTrue(controller.config_path.is_file())
            self.assertFalse(proxy.bound)

    def test_refresh_failure_does_not_invent_a_server_pool(self):
        with tempfile.TemporaryDirectory() as temporary:
            with patch.object(controller_module, "DATA_DIR", Path(temporary)):
                controller = FreeGateController(_FakeWindowsProxy())
            with patch.object(controller_module.build_clash, "main", return_value=1):
                with self.assertRaises(FreeGateError):
                    controller.refresh("JP,KR")


if __name__ == "__main__":
    import unittest

    unittest.main()
