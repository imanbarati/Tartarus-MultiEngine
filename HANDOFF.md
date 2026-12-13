# HANDOFF.md — Tartarus Multi-Engine Integration

**Date:** 2026-12-12  
**Author of this handoff:** Grok (xAI)  
**Repository:** https://github.com/imanbarati/Tartarus-MultiEngine  
**Source repos:**
- Target base: https://github.com/imanbarati/Tartarus-Portal (PattNG / v2rayNG fork + FreeGate SoftEther + Premium servers)
- Engine donor (Android): https://github.com/Floxu1/UAC-SNI-Spoofer-Android
- Related Windows client: https://github.com/Floxu1/UAC-SNI-Spoofer-Windows
- Key PR to incorporate: https://github.com/Floxu1/UAC-SNI-Spoofer-Android/pull/26 (Foxy engine)

---

## 1. Goal (what the user asked for)

1. Port the different tunnel engines from UAC-SNI-Spoofer-Android into Tartarus-Portal.
2. Specifically include the work from PR #26 (Foxy — Mozilla VPN / Fastly edges via Firefox Accounts).
3. Also produce a Windows port.
4. Write this HANDOFF.md before context runs out and push a new GitHub repository.

This is **not** a finished product. Full integration of 4–5 independent engines (with native Rust/Go cores, TUN bridges, account flows, and UI) is a multi-week effort requiring careful JNI / process isolation, licensing compliance, and testing on real Iranian networks.

---

## 2. Current state of the two main projects

### Tartarus-Portal (base)
- Fork of PattNG (Patterniha) → ultimately based on v2rayNG + Xray-core.
- Already has:
  - Premium servers tab (privacy-focused name + ping only)
  - FreeGate tab (SoftEther / VPN Gate on 443, country filter, ping sort)
  - Custom config import/edit
  - aether submodule + compile-aether.sh (Masque / WARP scaffolding marked “coming soon”)
  - hev-socks5-tunnel, compile-psiphon.sh, compile-pt.sh, fetch-psiphon-servers.sh
- UI: custom navy/white header, floating connect button, bottom nav.
- License: GPL-3.0
- Branch of interest: `my-releases`

### UAC-SNI-Spoofer-Android (engine donor)
Multi-engine Android VpnService client:

| Engine | Core | Config needed? | Notes |
|--------|------|----------------|-------|
| 1. Xray | Xray-core (VLESS/VMess/Trojan) + SNI spoofing / auto-config | Optional (has one-tap Auto) | Operator-aware (MCI / Irancell), ECH, failover |
| 2. Tor | Tor + WebTunnel bridges | No | |
| 3. UAC PoW | Aether (Rust, WARP/MASQUE h2) + Psiphon | No | Exit country selection |
| 4. UAC Direct | Custom Direct core (AGPL) + optional VPN Gate / RiseupVPN / Psiphon exit | No | HTTP/2 path |
| 5. Foxy (PR #26) | Firefox Accounts → Guardian API → Mozilla Fastly edges, HTTP/2 CONNECT, ClientHello split | Firefox login | New; rides Mozilla’s own infrastructure |

TUN processing: stable path + experimental Zeptun. Bilingual (FA/EN) Jetpack Compose UI.

Windows counterpart exists with Xray + Patterniha SNI spoofing and UAC PoW engines, system proxy + optional TUN (sing-box).

---

## 3. Recommended architecture for the unified client

Keep Tartarus-Portal as the UI / server-list shell and treat engines as pluggable backends.

```
Tartarus-MultiEngine/
├── android/                    # Main Android app (start from Tartarus-Portal)
│   ├── app/                    # UI, VpnService, engine selector
│   ├── engines/
│   │   ├── xray/               # Already largely present via Xray + PattNG
│   │   ├── tor/
│   │   ├── uac-pow/            # Aether + Psiphon (partially scaffolded)
│   │   ├── uac-direct/
│   │   └── foxy/               # From PR #26
│   └── ...
├── windows/                    # New desktop client (or fork of UAC-SNI-Spoofer-Windows)
│   ├── engines/                # Mirror the same engine set where possible
│   └── ...
├── cores/                      # Shared native / cross-compiled artifacts
│   ├── aether/
│   ├── xray/
│   ├── psiphon/
│   └── ...
├── docs/
│   ├── HANDOFF.md              # This file
│   ├── ENGINE-MATRIX.md
│   └── LICENSING.md
└── scripts/                    # compile-*.sh, fetch servers, etc.
```

**Engine selection model (Android):**
- Settings → TUN Engine (or a top-level engine picker on the connect screen).
- Each engine owns its own settings fragment, connect flow, and process/library lifecycle.
- VpnService remains the single entry point; the active engine provides the TUN fd / SOCKS / HTTP handler.

**Windows model:**
- Prefer the existing UAC-SNI-Spoofer-Windows as the base (already has dual engines + TUN/proxy).
- Add FreeGate / SoftEther and Premium server lists from Tartarus.
- Add Foxy if the Firefox Accounts + Guardian flow can be reimplemented in Python or via a small helper binary.

---

## 4. Concrete next steps (priority order)

### Phase 0 — Foundation (do first)
1. Clone Tartarus-Portal `my-releases` branch into this repo’s `android/` (or keep it as a submodule initially).
2. Document every existing compile script and submodule (aether, hev-socks5-tunnel, AndroidLibXrayLite, etc.).
3. Create `docs/LICENSING.md` that lists:
   - GPL-3.0 (Tartarus / PattNG / v2rayNG lineage)
   - MPL-2.0 (Xray-core)
   - AGPL-3.0 (UAC Direct / Aether contributions — careful with distribution)
   - Apache-2.0 (SoftEther Android module)
   - Mozilla / Firefox Accounts terms for Foxy
4. Decide whether the final product will be GPL-3.0 only or need dual-licensing / AGPL compliance notices.

### Phase 1 — Bring UAC PoW / Aether to parity
- Tartarus already has an aether submodule and compile script.
- Port the full UAC PoW connect path (Psiphon over WARP/MASQUE) from UAC-SNI-Spoofer-Android, including country picker and live route view.
- Re-use / extend the existing `compile-aether.sh` and `compile-psiphon.sh`.

### Phase 2 — UAC Direct
- Extract the Direct core (`libDirect.so` + JNI) and NOTICE/LICENSE from UAC-SNI-Spoofer-Android.
- Wire a fourth engine option that can use VPN Gate / RiseupVPN / Psiphon exits.

### Phase 3 — Tor + WebTunnel
- Add Tor binary + WebTunnel bridge support as Engine 2.
- Requires careful process management and bridge list updates.

### Phase 4 — Foxy (PR #26)
- Port the Foxy package:
  - `FxaClient` / `FxaCrypto` (Firefox Accounts device flow + PKCE + scoped keys)
  - `GuardianClient` (server list, proxy pass, quota)
  - `FoxyH2Session` (HTTP/2 CONNECT, HPACK, flow control, dual sessions)
  - `HelloSplit` (ClientHello fragmentation around SNI)
  - Local SOCKS / HTTP relays
- UI: country/city picker, connect sheet, exit-IP dialog, Persian RTL strings.
- **Legal note:** Using Mozilla’s infrastructure via an unofficial client may violate Mozilla VPN ToS. Document the risk clearly and consider making Foxy optional / experimental.

### Phase 5 — Windows
- Start from https://github.com/Floxu1/UAC-SNI-Spoofer-Windows.
- Add:
  - Tartarus Premium server list
  - FreeGate / SoftEther support (or document that SoftEther on Windows uses the official client)
  - Engine selector parity with Android where the cores exist
- Prefer sing-box or the existing TUN mode for system-wide traffic.

### Phase 6 — Polish
- Unified diagnostics page (already started for FreeGate).
- Consistent logging across engines.
- One-tap “best engine for current network” heuristic (MCI vs Irancell vs others).
- CI that builds arm64-v8a APK + Windows installer.

---

## 5. Key technical risks

| Risk | Mitigation |
|------|------------|
| AGPL on UAC Direct / Aether | Ship source, keep NOTICE files, or replace with MPL/Apache alternatives where possible |
| Process / memory isolation of multiple heavy cores | Run each engine in its own process or carefully manage library load/unload |
| TUN fd ownership | Only one engine owns the VpnService TUN at a time; clean shutdown is mandatory |
| Foxy ToS / account security | Encrypt tokens, make engine optional, document that it is unofficial |
| Binary size | Split APKs or use dynamic feature modules per engine |
| Iranian network variability | Keep operator-aware auto-config and multiple fallback engines |

---

## 6. Useful upstream links

- Tartarus-Portal: https://github.com/imanbarati/Tartarus-Portal
- UAC Android: https://github.com/Floxu1/UAC-SNI-Spoofer-Android
- UAC Windows: https://github.com/Floxu1/UAC-SNI-Spoofer-Windows
- Foxy PR: https://github.com/Floxu1/UAC-SNI-Spoofer-Android/pull/26
- PattNG: https://github.com/patterniha/PattNG
- Aether (patterniha): see submodule in Tartarus-Portal
- Xray-core: https://github.com/XTLS/Xray-core
- SoftEther: https://github.com/SoftEtherVPN/SoftEtherVPN

---

## 7. Immediate commands for the next developer / agent

```bash
# Clone this handoff repo
git clone https://github.com/imanbarati/Tartarus-MultiEngine.git
cd Tartarus-MultiEngine

# Bring in the current Tartarus-Portal as starting point
git submodule add -b my-releases https://github.com/imanbarati/Tartarus-Portal.git android/tartarus-portal
# or simply copy the tree and start editing

# Study the engine donor
git clone --depth 1 https://github.com/Floxu1/UAC-SNI-Spoofer-Android.git /tmp/uac-android
# Inspect PR 26
cd /tmp/uac-android && git fetch origin pull/26/head:foxy && git checkout foxy
```

Then open `docs/ENGINE-MATRIX.md` (to be written) and begin Phase 0 / Phase 1.

---

## 8. What was **not** done in this session

- No full code port of any engine.
- No working APK or Windows binary produced.
- No merging of Foxy source into the Tartarus tree.
- Licensing audit is only sketched.

This HANDOFF.md exists so the next person (or the next Grok session) can continue without losing context.

**Good luck. Keep the free internet open.**


---

## 9. Windows port status — 2026-12-13

- Added `windows/client` as a Git submodule pinned to `Floxu1/UAC-SNI-Spoofer-Windows@c0a4bd92ccc302f18914a53f304f9fbd17581f57`.
- The pinned Windows source reports app version `1.1.4` and contains Xray, UAC PoW (Aether/WARP + Psiphon), UAC Direct and Tor code/build paths.
- Added `scripts/build-windows.ps1`. It validates the exact source pin and redirects the app updater URL to this Tartarus repository before invoking the upstream release packager.
- Added `.github/workflows/windows-build.yml` for Windows 2025 x64 build, package tests, workflow artifacts and tag-triggered GitHub Releases. Release tag must match the pinned app version (currently `v1.1.4`).
- Current output includes portable ZIP, MSI, setup EXE, source ZIP, release manifest and SHA-256 sums. Packages are unsigned.
- **Not yet verified:** no Windows CI result or Windows 10/11 live tunnel smoke test has run in this repo. Do not call it release-ready until those pass.
- **Remaining integration:** Tartarus Premium server catalogue and FreeGate/SoftEther UI/engine, Foxy, and full Tartarus branding. The current Windows client retains upstream UAC naming and appearance.


---

## 10. VPN Gate / FreeGate implementation update — 2026-12-13

### Android — Tartarus-Portal
- The `my-releases` base already contains the native `:softether` Android module, `TartarusSoftEther` connection lifecycle, FreeGate UI, and OpenVPN fallback seam.
- PR #1 adds a direct HTTPS fetch of the official VPN Gate `/api/iphone/` CSV feed, JP+KR defaults, profile validation, IP deduplication, score/speed/ping ranking, and merging with the curated Tartarus panel list.
- The implementation keeps the public-vpn shared relay tier below individual volunteer nodes, preserves the last good cache on feed failure, and sanitizes fetched OpenVPN profiles before handing them to the OpenVPN library.
- The PR adds unit tests and makes the full Android build workflow eligible to run on the PR. As of this handoff, the repository Actions API has not reported a run; this work is not build-verified or merged.

### Windows — Tartarus-MultiEngine
- Added `windows/vpngate/auto-sub` at commit `32099b1dc2ddf9f227c5c6f16af9428885c9b6ba`.
- Added `windows/freegate` and `scripts/apply-windows-freegate.py`. The overlay copies Auto Sub's generator and MIT notice into the client, adds a FreeGate page and a controller that verifies actual proxy traffic before applying WinINET settings.
- Mihomo is pinned to official v1.19.35 Windows x64 compatible archive SHA-256 `ef7dd4dfd66a3c0f89325b6a69a946ca0962f5419c2e35df70d64647cde5dc6a`; GPL-3.0 notice is shipped with the runtime.
- The first two Windows CI runs failed in the upstream PyInstaller invocation because its `--distpath` argument arrived empty. The overlay now overwrites `build.ps1` with absolute-path validation and a PowerShell argument array, and runs FreeGate controller regression tests before engine preparation. The corrected build has not yet been rerun.
- **Important scope:** Windows FreeGate currently uses Mihomo/OpenVPN in local system-proxy mode. It is not the native SoftEther VPN Client and does not provide a system-wide TUN. Native SoftEther service/adapter integration and the Tartarus Premium catalogue remain open tasks.

Do not create a release tag, declare the package working, or merge the follow-up integration PR until the corrected Windows build and Android test/build have successful checks. Real-device/real-network connection smoke tests are separate from CI and are still required.


---

## 11. Native Windows SoftEther follow-through — 2026-12-13

- The Windows FreeGate page now offers **SoftEther (native, full tunnel)** by default and **OpenVPN/Mihomo (proxy only)** as a separately selected fallback.
- `windows/freegate/softether.py` drives the user's installed official SoftEther VPN Client via `vpncmd`: starts/checks the `sevpnclient` service, ensures a Tartarus virtual adapter, creates a Tartarus-owned account on the VPN Gate `vpngate` hub, uses the documented public `vpn` credentials and TCP 443, then waits for a connected status and verifies the external exit IP.
- The SoftEther client itself is not bundled. The page's Install SoftEther link opens the official VPN Gate Windows guide; adapter/driver creation requires elevation. OpenVPN/Mihomo stays proxy-only and restores the previous WinINET configuration.
- Native SoftEther controller tests cover host validation, command argument construction and status parsing. The Windows overlay and workflow copy/compile both controller test modules.
- **Not yet runtime-verified:** SoftEther has not been installed/connected on a real Windows 10/11 device in this session. The last CI run failed earlier at an exact donor UI page-map anchor; that anchor is now corrected. The next Actions run must prove both the overlay and installer build.
- Android keeps its existing native SoftEther module; its direct live Auto Sub feed integration remains in Tartarus-Portal PR #1 and Android Actions still reports no run.
