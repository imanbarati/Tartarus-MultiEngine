from __future__ import annotations

import ipaddress
import os
import re
import subprocess
import threading
import time
from pathlib import Path
from typing import Callable, Iterable

import requests


SOFTETHER_GUIDE_URL = "https://www.vpngate.net/en/howto_softether.aspx"
SOFTETHER_ACCOUNT = "TartarusFreeGate"
SOFTETHER_NIC = "TartarusFreeGate"
SOFTETHER_HUB = "vpngate"
SOFTETHER_USERNAME = "vpn"
SOFTETHER_PASSWORD = "vpn"
SOFTETHER_PORT = 443


class SoftEtherError(RuntimeError):
    """A bounded, user-displayable native SoftEther failure."""


class WindowsSoftEtherController:
    """Native VPN Gate SoftEther client controller for Windows.

    Uses the official installed SoftEther VPN Client and its vpncmd interface.
    The client owns a virtual NIC and default route, so this is a full-tunnel
    engine rather than the separate Mihomo/WinINET proxy fallback.
    """

    def __init__(
        self,
        log: Callable[[str], None] | None = None,
        *,
        vpncmd_path: str | Path | None = None,
        runner=None,
    ):
        self.log = log or (lambda _message: None)
        self._vpncmd_override = Path(vpncmd_path) if vpncmd_path else None
        self._runner = runner or subprocess.run
        self.connected = False
        self.current_server = ""
        self.current_host = ""
        self._cancel = threading.Event()

    @staticmethod
    def validate_host(host: str) -> str:
        value = str(host or "").strip().strip("[]")
        if not value or len(value) > 253:
            raise SoftEtherError("The selected VPN Gate server has no valid host.")
        try:
            address = ipaddress.ip_address(value)
        except ValueError:
            address = None
        if address is not None:
            if address.version != 4 or not address.is_global:
                raise SoftEtherError("VPN Gate host must be a public IPv4 address.")
            return str(address)

        if not re.fullmatch(r"[A-Za-z0-9.-]+", value):
            raise SoftEtherError("The selected VPN Gate host contains invalid characters.")
        if value.startswith(".") or value.endswith(".") or ".." in value:
            raise SoftEtherError("The selected VPN Gate host is malformed.")
        labels = value.lower().split(".")
        if len(labels) < 2 or labels[-1] in {"localhost", "local", "invalid", "test"}:
            raise SoftEtherError("The selected VPN Gate host must be a public hostname.")
        if any(
            len(label) > 63 or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", label)
            for label in labels
        ):
            raise SoftEtherError("The selected VPN Gate hostname is malformed.")
        return value

    @staticmethod
    def status_is_connected(output: str) -> bool:
        normalized = re.sub(r"\s+", " ", str(output or "")).lower()
        if "disconnected" in normalized or "disconnecting" in normalized:
            return False
        return bool(
            re.search(r"(?:connection\s+)?status\s*[:|=]\s*(?:1\s*\()?connected\b", normalized)
            or re.search(r"\bconnection\s+is\s+connected\b", normalized)
        )

    @staticmethod
    def _candidate_paths() -> list[Path]:
        roots = []
        for env_name in ("ProgramFiles", "ProgramFiles(x86)"):
            value = os.environ.get(env_name)
            if value:
                roots.append(Path(value))
        roots.extend((Path(r"C:\Program Files"), Path(r"C:\Program Files (x86)")))
        found = []
        for root in roots:
            found.extend((
                root / "SoftEther VPN Client" / "vpncmd.exe",
                root / "SoftEther VPN Client" / "vpncmd_x64.exe",
            ))
        return list(dict.fromkeys(found))

    def locate_vpncmd(self) -> Path:
        if self._vpncmd_override:
            if self._vpncmd_override.is_file():
                return self._vpncmd_override
            raise SoftEtherError(f"vpncmd.exe was not found at {self._vpncmd_override}.")
        configured = os.environ.get("SOFTETHER_VPNCMD")
        if configured and Path(configured).is_file():
            return Path(configured)
        for candidate in self._candidate_paths():
            if candidate.is_file():
                return candidate
        raise SoftEtherError(
            "Native SoftEther is not installed. Install the official SoftEther VPN Client "
            "once (the VPN Gate guide button opens the Windows instructions), then refresh here."
        )

    def _run(self, *args: str, timeout: int = 20, check: bool = True):
        vpncmd = self.locate_vpncmd()
        command = [str(vpncmd), "localhost", "/CLIENT", "/CMD", *map(str, args)]
        try:
            result = self._runner(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                creationflags=(
                    getattr(subprocess, "CREATE_NO_WINDOW", 0)
                    if os.name == "nt" else 0
                ),
            )
        except subprocess.TimeoutExpired as exc:
            raise SoftEtherError(f"SoftEther vpncmd timed out running {args[0]}.") from exc
        except OSError as exc:
            raise SoftEtherError(f"Could not start SoftEther vpncmd: {exc}") from exc
        output = (result.stdout or "") + "\n" + (result.stderr or "")
        if check and result.returncode != 0:
            detail = output.strip().splitlines()
            reason = detail[-1] if detail else f"vpncmd exit code {result.returncode}"
            raise SoftEtherError(f"SoftEther {args[0]} failed: {reason[-500:]}")
        return result, output

    def _ensure_service(self) -> None:
        self.locate_vpncmd()
        # The standard SoftEther Windows service name is sevpnclient.
        # It is already running on most installations; start it only if
        # needed and let vpncmd perform the authoritative readiness check.
        try:
            query = self._runner(
                ["sc.exe", "query", "sevpnclient"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
                creationflags=(
                    getattr(subprocess, "CREATE_NO_WINDOW", 0)
                    if os.name == "nt" else 0
                ),
            )
        except (OSError, subprocess.SubprocessError):
            query = None
        query_text = ((query.stdout or "") + (query.stderr or "")) if query else ""
        if "RUNNING" not in query_text.upper():
            try:
                self._runner(
                    ["sc.exe", "start", "sevpnclient"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=20,
                    creationflags=(
                        getattr(subprocess, "CREATE_NO_WINDOW", 0)
                        if os.name == "nt" else 0
                    ),
                )
            except (OSError, subprocess.SubprocessError):
                pass
        deadline = time.monotonic() + 12
        last_error = ""
        while time.monotonic() < deadline:
            try:
                self._run("VersionGet", timeout=8)
                return
            except SoftEtherError as exc:
                last_error = str(exc)
                time.sleep(0.75)
        raise SoftEtherError(
            "SoftEther VPN Client service is not ready. Run the app as administrator "
            "and check the 'sevpnclient' Windows service. " + last_error
        )

    def _ensure_adapter(self) -> None:
        _, output = self._run("NicList")
        if SOFTETHER_NIC.lower() in output.lower():
            return
        self.log("Creating the SoftEther virtual network adapter (Windows may ask to install its driver).")
        self._run("NicCreate", SOFTETHER_NIC, timeout=60)
        _, output = self._run("NicList", timeout=15)
        if SOFTETHER_NIC.lower() not in output.lower():
            raise SoftEtherError("SoftEther did not register the Tartarus virtual network adapter.")

    @staticmethod
    def account_create_arguments(host: str) -> tuple[str, ...]:
        """Build the documented vpncmd AccountCreate arguments."""
        safe_host = WindowsSoftEtherController.validate_host(host)
        return (
            "AccountCreate",
            SOFTETHER_ACCOUNT,
            f"/SERVER:{safe_host}:{SOFTETHER_PORT}",
            f"/HUB:{SOFTETHER_HUB}",
            f"/USERNAME:{SOFTETHER_USERNAME}",
            f"/NICNAME:{SOFTETHER_NIC}",
        )

    def _prepare_account(self, host: str) -> None:
        name = SOFTETHER_ACCOUNT
        # Reuse a single named account. Disconnect/delete are idempotent for
        # this client-owned profile; no other user's VPN accounts are touched.
        self._run("AccountDisconnect", name, check=False)
        self._run("AccountDelete", name, check=False)
        self._run(*self.account_create_arguments(host))
        self._run(
            "AccountPasswordSet",
            name,
            f"/PASSWORD:{SOFTETHER_PASSWORD}",
            "/TYPE:standard",
        )
        self._run("AccountStatusHide", name, check=False)

    def _get_exit_ip(self) -> str | None:
        session = requests.Session()
        session.trust_env = False
        try:
            for url in (
                "https://api.ipify.org?format=json",
                "https://www.cloudflare.com/cdn-cgi/trace",
            ):
                try:
                    response = session.get(
                        url,
                        timeout=(5, 10),
                        headers={"User-Agent": "Tartarus-FreeGate/1.0", "Connection": "close"},
                    )
                    if not response.ok:
                        continue
                    if "ipify" in url:
                        value = str(response.json().get("ip", "")).strip()
                    else:
                        value = next(
                            (line[3:].strip() for line in response.text.splitlines() if line.startswith("ip=")),
                            "",
                        )
                    if value:
                        return value
                except (requests.RequestException, ValueError):
                    continue
        finally:
            session.close()
        return None

    def _wait_connected(self, timeout: float = 22.0) -> str:
        deadline = time.monotonic() + timeout
        last_output = ""
        while time.monotonic() < deadline:
            if self._cancel.is_set():
                self._run("AccountDisconnect", SOFTETHER_ACCOUNT, check=False)
                raise SoftEtherError("SoftEther connection was cancelled.")
            result, output = self._run(
                "AccountStatusGet",
                SOFTETHER_ACCOUNT,
                timeout=12,
                check=False,
            )
            last_output = output
            if result.returncode == 0 and self.status_is_connected(output):
                return output
            time.sleep(1.0)
        detail = last_output.strip().splitlines()
        reason = detail[-1] if detail else "VPN Gate did not report Connected."
        raise SoftEtherError(f"SoftEther connection timed out: {reason[-400:]}")

    def connect_from_pool(self, servers: Iterable[dict[str, str]], limit: int = 5) -> dict:
        if self.connected:
            return {
                "active": True,
                "backend": "softether",
                "server": self.current_server,
                "host": self.current_host,
            }
        candidates = list(servers)[: max(1, min(int(limit), 10))]
        if not candidates:
            raise SoftEtherError("Refresh the VPN Gate list before connecting.")
        self._cancel.clear()
        self._ensure_service()
        self._ensure_adapter()
        before_ip = self._get_exit_ip()
        failures = []
        for server in candidates:
            if self._cancel.is_set():
                raise SoftEtherError("SoftEther connection was cancelled.")
            host = self.validate_host(server.get("server", ""))
            name = str(server.get("name", host))[:80]
            try:
                self.log(f"Trying native SoftEther VPN Gate server {name} ({host}:443).")
                self._prepare_account(host)
                self._run("AccountConnect", SOFTETHER_ACCOUNT, timeout=15)
                self._wait_connected()
                if self._cancel.is_set():
                    self._run("AccountDisconnect", SOFTETHER_ACCOUNT, check=False)
                    raise SoftEtherError("SoftEther connection was cancelled.")
                after_ip = self._get_exit_ip()
                if not after_ip:
                    raise SoftEtherError("SoftEther reports Connected, but the external traffic check failed.")
                if before_ip and after_ip == before_ip:
                    raise SoftEtherError("SoftEther connected but the public exit IP did not change.")
                self.connected = True
                self.current_server = name
                self.current_host = host
                self.log(f"Native SoftEther tunnel verified. Exit IP: {after_ip}.")
                return {
                    "active": True,
                    "backend": "softether",
                    "server": name,
                    "host": host,
                    "exit_ip": after_ip,
                }
            except SoftEtherError as exc:
                failures.append(f"{name}: {exc}")
                self.log(f"SoftEther candidate failed: {name}: {exc}")
                self._run("AccountDisconnect", SOFTETHER_ACCOUNT, check=False)
                if self._cancel.is_set():
                    raise SoftEtherError("SoftEther connection was cancelled.") from exc
        joined = " | ".join(failures[-5:])
        raise SoftEtherError("No tested VPN Gate SoftEther server connected. " + joined[-1500:])

    def cancel_connect(self) -> None:
        """Signal a pending server attempt to stop at the next safe poll."""
        self._cancel.set()

    def disconnect(self) -> None:
        self._cancel.set()
        if not self.connected:
            # There may still be a pending attempt after a failed handshake.
            self._run("AccountDisconnect", SOFTETHER_ACCOUNT, check=False)
            return
        try:
            self._run("AccountDisconnect", SOFTETHER_ACCOUNT, timeout=15, check=False)
        finally:
            self.connected = False
            self.current_server = ""
            self.current_host = ""
        self.log("Native SoftEther VPN Gate tunnel disconnected.")

    def shutdown(self) -> None:
        self.cancel_connect()
        # Do not require SoftEther to be installed just to exit Tartarus.
        # A pending connect worker observes cancellation and performs its
        # own AccountDisconnect before it exits.
        if not self.connected:
            return
        try:
            self.disconnect()
        except SoftEtherError as exc:
            self.log(f"SoftEther shutdown warning: {exc}")
