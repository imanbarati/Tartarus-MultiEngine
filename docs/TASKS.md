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
- [ ] Run the first Windows CI build and fix any failures
- [ ] Live connection smoke tests on Windows 10 and 11 (Xray, PoW, Direct, Tor)
- [ ] Port Tartarus Premium server catalogue to Windows
- [ ] Port Tartarus FreeGate / SoftEther connection flow to Windows
- [ ] Decide whether to rebrand installer, executable, data directory and UI fully
- [ ] Code-sign the installer and executable (requires a signing certificate)

## Phase 6 — Polish

- [ ] Diagnostics, CI, full license audit, optional WASM spike

---

## Session notes

### 2026-12-13 — Windows port build foundation
- Added `windows/client` as a pinned submodule to the Windows desktop donor at `c0a4bd9`.
- Added a reproducible PowerShell wrapper; it changes the Windows app's update repository to this project before packaging.
- Added a Windows x64 workflow that builds a portable ZIP, MSI, setup EXE, source archive and SHA-256 manifest; PR/push runs upload artifacts, matching version tags publish a release.
- The donor source currently exposes Xray, UAC PoW, Direct and Tor paths. Tartarus Premium and FreeGate are still separate integration work.
- Build and runtime verification are pending a Windows Actions run. Do not mark the port "working" until the first CI run and Windows smoke test pass.
