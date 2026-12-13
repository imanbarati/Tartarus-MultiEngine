# Windows FreeGate / VPN Gate

This Windows integration consumes the pinned upstream `vpngate-auto-sub` generator and offers two distinct VPN Gate connection backends: native SoftEther (default) and OpenVPN/Mihomo (fallback).

## Native SoftEther (default)

- Uses the official installed SoftEther VPN Client through its documented `vpncmd` CLI.
- Creates/reuses a dedicated virtual adapter and a Tartarus-owned connection profile.
- Connects to the VPN Gate `vpngate` virtual hub with the public `vpn` / `vpn` credentials over SoftEther TCP 443. The OpenVPN profile's port is not reused for native SoftEther.
- Tries the selected volunteer server first, then up to five ranked candidates from the refreshed Auto Sub pool.
- Requires the official Windows SoftEther VPN Client to be installed once. Use the in-app **Install SoftEther** link, which opens the [VPN Gate Windows SoftEther guide](https://www.vpngate.net/en/howto_softether.aspx). The app must run elevated when the virtual adapter is created.
- Verifies a connection using SoftEther's account status and a public exit-IP check. The SoftEther client installs a virtual adapter and default gateway, making this the full-tunnel option.

## OpenVPN / Mihomo (fallback)

- Runtime: pinned Mihomo v1.19.35 Windows x64 compatible binary, archive SHA-256 verification, automatic `url-test` selection, and a real traffic probe before the Windows proxy is changed.
- Shutdown: restores the user's prior WinINET proxy state before stopping Mihomo.
- This fallback is proxy-only; apps that ignore Windows proxy settings are not covered.

The Android app keeps its existing native `:softether` module. VPN Gate nodes are volunteer relays with independent operators; do not treat them as trusted exits or use them for sensitive traffic.
