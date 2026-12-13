from __future__ import annotations

from unittest import TestCase

from uac_desktop.vpngate.softether import (
    SOFTETHER_HUB,
    SOFTETHER_NIC,
    SOFTETHER_PASSWORD,
    SOFTETHER_PORT,
    SOFTETHER_USERNAME,
    SoftEtherError,
    WindowsSoftEtherController,
)


class WindowsSoftEtherControllerTests(TestCase):
    def test_vpngate_hosts_are_validated(self):
        self.assertEqual(
            "1.2.3.4",
            WindowsSoftEtherController.validate_host("1.2.3.4"),
        )
        self.assertEqual(
            "vpn.example.net",
            WindowsSoftEtherController.validate_host("vpn.example.net"),
        )
        for invalid in ("", "localhost", "127.0.0.1", "192.168.1.1", "203.0.113.10", "bad host", "example..net", "-bad.net"):
            with self.subTest(host=invalid):
                with self.assertRaises(SoftEtherError):
                    WindowsSoftEtherController.validate_host(invalid)

    def test_account_create_uses_native_vpngate_endpoint(self):
        args = WindowsSoftEtherController.account_create_arguments("1.2.3.4")

        self.assertEqual("AccountCreate", args[0])
        self.assertEqual("TartarusFreeGate", args[1])
        self.assertIn(f"/SERVER:1.2.3.4:{SOFTETHER_PORT}", args)
        self.assertIn(f"/HUB:{SOFTETHER_HUB}", args)
        self.assertIn(f"/USERNAME:{SOFTETHER_USERNAME}", args)
        self.assertIn(f"/NICNAME:{SOFTETHER_NIC}", args)
        self.assertEqual("vpn", SOFTETHER_PASSWORD)
        self.assertEqual(443, SOFTETHER_PORT)
        self.assertTrue(SOFTETHER_NIC.isalnum())

    def test_status_parser_only_accepts_connected_state(self):
        for output in (
            "Connection Status: Connected",
            "Status | Connected",
            "Connection Status = 1 (Connected)",
            "Connection is Connected",
        ):
            with self.subTest(output=output):
                self.assertTrue(WindowsSoftEtherController.status_is_connected(output))

        for output in (
            "Connection Status: Disconnected",
            "Status | Connecting",
            "Connection Status: Disconnecting",
            "",
        ):
            with self.subTest(output=output):
                self.assertFalse(WindowsSoftEtherController.status_is_connected(output))

    def test_invalid_host_never_becomes_a_vpncmd_argument(self):
        with self.assertRaises(SoftEtherError):
            WindowsSoftEtherController.account_create_arguments("host /CMD malicious")


if __name__ == "__main__":
    import unittest

    unittest.main()
