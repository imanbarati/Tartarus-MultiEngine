# Engines (planned)

One folder per tunnel engine. Host (Android VpnService / Windows) owns TUN; engine provides the connect path.

| Folder | Engine | Status |
|--------|--------|--------|
| `xray/` | Xray + existing PattNG path | Present upstream |
| `uac-pow/` | Aether + Psiphon | Scaffolded upstream (aether submodule) |
| `uac-direct/` | UAC Direct | Not yet |
| `tor/` | Tor + WebTunnel | Not yet |
| `foxy/` | Mozilla / Fastly (PR #26) | Not yet |
| `freegate/` | SoftEther FreeGate | Present upstream |

Keep each engine’s native bits and license NOTICE here or as a submodule. Prefer the smallest interface: start / stop / status.
