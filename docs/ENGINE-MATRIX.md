# Engine Matrix

| # | Engine | Android status in Tartarus | Windows status in pinned client | Priority |
|---|--------|----------------------------|---------------------------------|----------|
| 1 | Xray (+ SNI spoof / auto) | Present in Tartarus-Portal lineage | Present in pinned desktop source | Keep & improve |
| 2 | Tor + WebTunnel | Missing in Tartarus | Tor UI/runtime paths included in pinned desktop source | High |
| 3 | UAC PoW (Aether + Psiphon) | Scaffolded (Aether submodule) | Present in pinned desktop source; native build scripts included | High |
| 4 | UAC Direct | Missing in Tartarus | Direct UI/runtime paths and native build scripts included | High |
| 5 | Foxy (Mozilla / Fastly, PR #26) | Not integrated | Missing | Experimental |
| — | FreeGate / VPN Gate | Native SoftEther + cached VPN Gate list present; direct Auto Sub live-feed integration in PR | VPN Gate OpenVPN/Mihomo page and server-pool generator integrated in this branch; Windows system proxy only | Keep |
| — | Native SoftEther client | Present in Tartarus-Portal via `:softether` module | Not yet ported to Windows; requires the Windows VPN Client/service and virtual-adapter lifecycle | High |
| — | Premium servers | Present in Tartarus-Portal | Not yet ported to Windows | Keep |

**Verification note:** the VPN Gate Windows row currently means the source overlay is implemented: it fetches and ranks volunteer nodes, writes a Mihomo pool and provides a proxy-mode UI with a pre-proxy traffic check and WinINET restoration. The Windows build has not yet passed CI and live tunnel connectivity has not been verified. This is not a native SoftEther Windows client and it does not provide a system-wide TUN.
