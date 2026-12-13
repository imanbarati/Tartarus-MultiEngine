# Engine Matrix

| # | Engine | Android status in Tartarus | Windows status in pinned client | Priority |
|---|--------|----------------------------|---------------------------------|----------|
| 1 | Xray (+ SNI spoof / auto) | Present in Tartarus-Portal lineage | Present in pinned desktop source | Keep & improve |
| 2 | Tor + WebTunnel | Missing in Tartarus | Tor UI/runtime paths included in pinned desktop source | High |
| 3 | UAC PoW (Aether + Psiphon) | Scaffolded (Aether submodule) | Present in pinned desktop source; native build scripts included | High |
| 4 | UAC Direct | Missing in Tartarus | Direct UI/runtime paths and native build scripts included | High |
| 5 | Foxy (Mozilla / Fastly, PR #26) | Not integrated | Missing | Experimental |
| — | FreeGate (SoftEther) | Present in Tartarus-Portal | Not yet ported to Windows | Keep |
| — | Premium servers | Present in Tartarus-Portal | Not yet ported to Windows | Keep |

**Verification note:** "Present" means source/build integration exists in the pinned Windows client. Live tunnel connectivity has not been verified by this repository's CI and must be smoke-tested on Windows 10/11 before calling an engine production-ready.
