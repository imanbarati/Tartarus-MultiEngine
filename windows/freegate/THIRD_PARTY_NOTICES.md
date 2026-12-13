# Windows VPN Gate third-party notices

## vpngate-auto-sub

The VPN Gate feed parser and Mihomo configuration generator are sourced from
[imanbarati/vpngate-auto-sub](https://github.com/imanbarati/vpngate-auto-sub),
pinned at commit `32099b1dc2ddf9f227c5c6f16af9428885c9b6ba`.

License: MIT. Copyright © 2026 erick-hj010. The complete upstream license is
preserved in `uac_desktop/vpngate/LICENSE.vpngate-auto-sub` in the packaged
source archive.

## Mihomo

The Windows runtime bundles Mihomo v1.19.35, the official Windows x64 compatible
build from [MetaCubeX/mihomo](https://github.com/MetaCubeX/mihomo/releases/tag/v1.19.35).

License: GNU GPL-3.0. The package includes `mihomo-LICENSE`; corresponding
source is available at
[MetaCubeX/mihomo v1.19.35](https://github.com/MetaCubeX/mihomo/tree/v1.19.35).
The exact binary archive is checksum-pinned in `install-vpngate.ps1`.

## VPN Gate public relays

VPN Gate servers are operated by independent volunteers. Their availability,
routing, logging practices and exit jurisdiction are not controlled by Tartarus.
The client verifies actual traffic through the selected pool before enabling
the Windows system proxy, but this is not a guarantee of server trustworthiness.
Avoid sending sensitive traffic through volunteer exits.
