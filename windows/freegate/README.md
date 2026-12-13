# Windows FreeGate / VPN Gate

This Windows integration consumes the upstream `vpngate-auto-sub` generator and bundles Mihomo to run VPN Gate OpenVPN profiles as a country-aware, health-checked proxy pool.

- Source feed: official VPN Gate `/api/iphone/` CSV over HTTPS.
- Default country pool: JP + KR; the page exposes country selections.
- Ranking and filtering: upstream `build_clash.py`, including IP reputation metadata and TCP-only selection.
- Runtime: pinned Mihomo Windows x64 binary, automatic `url-test` selection, and a real traffic probe before the Windows proxy is changed.
- Shutdown: restores the user's prior WinINET proxy state before stopping Mihomo.

**Important distinction:** this is the OpenVPN/Mihomo VPN Gate backend. It is not the native SoftEther VPN Client. Tartarus Android already uses its native `:softether` module for SoftEther/FreeGate. A Windows-native SoftEther client/service, adapter installation, and lifecycle integration are separate work and must not be presented as complete by this backend.

The FreeGate UI warns users that only apps honoring the Windows system proxy are covered; it does not claim to provide a system-wide TUN tunnel.
