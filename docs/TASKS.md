# Ordered Tasks for Tartarus-MultiEngine

---

## Phase 0 — Foundation

- [x] Identify Tartarus-Portal branch and submodules (`my-releases`)
- [x] Document submodules + compile scripts
- [x] Add engine interface stub (`engines/Engine.kt`)
- [x] Copy / adapt `compile-aether.sh`
- [ ] Add Tartarus-Portal as submodule under `android/tartarus-portal`
- [ ] `THIRD_PARTY_NOTICES.md` skeleton
- [ ] Update Android ENGINE-MATRIX after full import

## Phase 1 — UAC PoW / Aether (Android)

- [ ] `git submodule add` aether
- [ ] Run `scripts/compile-aether.sh` (needs NDK + Rust)
- [ ] Package `libaether.so` for arm64-v8a
- [ ] Implement `TunnelEngine` for `UAC_POW` (start/stop/status only)
- [ ] Register + one UI picker entry
- [ ] Psiphon-over path (reuse upstream compile-psiphon / fetch scripts)

## Phase 2 — UAC Direct (Android)

- [ ] Extract Direct core + NOTICE from UAC-SNI-Spoofer-Android
- [ ] `TunnelEngine` for `UAC_DIRECT`

## Phase 3 — Tor (Android)

- [ ] Tor + WebTunnel binary + `TunnelEngine`

## Phase 4 — Foxy (experimental)

- [ ] PR #26 pieces behind a flag

## Phase 5 — Windows desktop

- [x] Select UAC-SNI-Spoofer-Windows as the Windows base
- [x] Pin upstream revision `c0a4bd92ccc302f18914a53f304f9fbd17581f57`
- [x] Add reproducible x64 build wrapper
- [x] Add Windows 2025 GitHub Actions build/test workflow
- [x] Redirect the packaged app's update checker to Tartarus-MultiEngine releases
- [x] Pin `vpngate-auto-sub` at `32099b1dc2ddf9f227c5c6f16af9428885c9b6ba`
- [x] Add a Windows FreeGate page using the Auto Sub server pool
- [x] Add native SoftEther/vpncmd controller (VPN Gate hub, public credentials, TCP 443, virtual adapter and full-tunnel route)
- [x] Add OpenVPN/Mihomo proxy-only fallback with pinned Mihomo v1.19.35 and archive SHA-256 verification
- [x] Restore the previous WinINET proxy settings on OpenVPN/Mihomo disconnect
- [x] Add native SoftEther and OpenVPN controller regression tests to the packaging build
- [x] Fix the observed empty PyInstaller `--distpath` by passing absolute paths and argument arrays
- [ ] Rerun Windows CI and obtain a green portable/MSI/installer build
- [ ] Live connection smoke tests on Windows 10 and 11 (Xray, PoW, Direct, Tor, VPN Gate)
- [ ] Install/test the official SoftEther VPN Client on a Windows 10/11 machine and verify adapter creation, default route, connect/disconnect and exit-IP change
- [ ] Port Tartarus Premium server catalogue to Windows
- [ ] Decide whether to rebrand installer, executable, data directory and UI fully
- [ ] Code-sign the installer and executable (requires a signing certificate)

## Phase 6 — Polish

- [ ] Diagnostics, CI, full license audit, optional WASM spike

---

## Session notes

### 2026-12-13 — Windows port and VPN Gate integration
- Added `windows/client` as a pinned submodule at `c0a4bd9`; the upstream Xray, UAC PoW, Direct and Tor build paths remain the base.
- Added a pinned `windows/vpngate/auto-sub` submodule and a Tartarus FreeGate overlay that installs Mihomo v1.19.35 after SHA-256 verification.
- Added a FreeGate page using the pinned Auto Sub pool, with native SoftEther/vpncmd as the default Windows full-tunnel backend and OpenVPN/Mihomo as a separate proxy-only fallback.
- Added native SoftEther setup, adapter/account management and exit-IP verification tests; the official SoftEther VPN Client must be installed once on Windows.
- The first follow-up build corrected the empty PyInstaller `--distpath` but exposed an incorrect UI page-map insertion anchor. That anchor has been fixed; the next Windows CI run must confirm the complete overlay and packaging build.
- Live Windows 10/11 native SoftEther and OpenVPN connection tests remain open. The Tartarus Premium catalogue remains outstanding.

### Android VPN Gate integration
- Tartarus-Portal already contains the native SoftEther `:softether` module and FreeGate UI. The Auto Sub feed parser, JP/KR default pool, deduplication, merge policy and OpenVPN profile sanitization are submitted in Tartarus-Portal PR #1.
- Android Actions has not produced a run for that PR yet; do not mark it verified or merge it until the test/build path has run.
