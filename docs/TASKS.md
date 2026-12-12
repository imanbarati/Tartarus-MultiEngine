# Ordered Tasks for Tartarus-MultiEngine

---

## Phase 0 — Foundation

- [x] Identify Tartarus-Portal branch and submodules (`my-releases`)
- [x] Document submodules + compile scripts
- [x] Add engine interface stub (`engines/Engine.kt`)
- [x] Copy / adapt `compile-aether.sh`
- [ ] Add Tartarus-Portal as submodule under `android/tartarus-portal`
- [ ] `THIRD_PARTY_NOTICES.md` skeleton
- [ ] Update ENGINE-MATRIX after full import

## Phase 1 — UAC PoW / Aether

- [ ] `git submodule add` aether
- [ ] Run `scripts/compile-aether.sh` (needs NDK + Rust)
- [ ] Package `libaether.so` for arm64-v8a
- [ ] Implement `TunnelEngine` for `UAC_POW` (start/stop/status only)
- [ ] Register + one UI picker entry
- [ ] Psiphon-over path (reuse upstream compile-psiphon / fetch scripts)

## Phase 2 — UAC Direct

- [ ] Extract Direct core + NOTICE from UAC-SNI-Spoofer-Android
- [ ] `TunnelEngine` for `UAC_DIRECT`

## Phase 3 — Tor

- [ ] Tor + WebTunnel binary + `TunnelEngine`

## Phase 4 — Foxy (experimental)

- [ ] PR #26 pieces behind a flag

## Phase 5 — Windows

- [ ] Base decision + Xray/PoW parity

## Phase 6 — Polish

- [ ] Diagnostics, CI, license audit, optional WASM spike

---

## Session notes

### 2026-12-12 port session
- Added minimal `TunnelEngine` / `EngineRegistry` contract.
- Ported aether build script into `scripts/compile-aether.sh`.
- Wrote per-engine READMEs for uac-pow (next), xray, freegate.
- Full app tree still lives upstream; next human/agent should submodule Tartarus-Portal then implement only `UAC_POW.start/stop/status`.
