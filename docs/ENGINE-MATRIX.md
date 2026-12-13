# Engine Matrix

| # | Engine | Android status in Tartarus | Windows status in pinned client | Priority |
|---|--------|----------------------------|---------------------------------|----------|
| 1 | Xray (+ SNI spoof / auto) | Present in Tartarus-Portal lineage | Present in pinned desktop source | Keep & improve |
| 2 | Tor + WebTunnel | Missing in Tartarus | Tor UI/runtime paths included in pinned desktop source | High |
| 3 | UAC PoW (Aether + Psiphon) | Scaffolded (Aether submodule) | Present in pinned desktop source; native build scripts included | High |
| 4 | UAC Direct | Missing in Tartarus | Direct UI/runtime paths and native build scripts included | High |
| 5 | Foxy (Mozilla / Fastly, PR #26) | Not integrated | Missing | Experimental |
| — | FreeGate / VPN Gate | Native SoftEther + live Auto Sub feed in follow-up PR; Android build pending | Native SoftEther/vpncmd full-tunnel controller + OpenVPN/Mihomo proxy fallback; external SoftEther Client prerequisite; CI pending | Keep |
| — | Premium servers | Present in Tartarus-Portal | Not yet ported to Windows | Keep |

**Verification note:** the source overlay now contains both native SoftEther and OpenVPN/Mihomo implementations. Native SoftEther uses the official installed Windows VPN Client/vpncmd and its virtual adapter; OpenVPN/Mihomo remains proxy-only. The Windows build and Windows 10/11 live network connection have not yet passed verification. Android source already has native SoftEther; its new live feed is still in PR #1 and Android Actions has not reported a build.
