# Ordered Tasks for Tartarus-MultiEngine

Check items off as they are completed. Keep this file the single source of “what’s next”.

---

## Phase 0 — Foundation (do first)

- [x] Identify Tartarus-Portal branch and submodules (`my-releases`)
- [x] Document submodules + compile script names in `docs/BUILD.md`
- [ ] Clone / copy Tartarus-Portal into `android/` (submodule or tree)
- [ ] Create top-level `THIRD_PARTY_NOTICES.md` skeleton
- [ ] Confirm GPL-3.0 baseline and note AGPL risk from UAC Direct / Aether
- [ ] Update ENGINE-MATRIX.md after import

## Phase 1 — UAC PoW / Aether (highest value next)

- [ ] Make aether compile cleanly for arm64-v8a
- [ ] Port or re-implement Psiphon-over-WARP/MASQUE connect path
- [ ] Add engine selector UI entry for “UAC PoW”
- [ ] Country / Auto exit selection
- [ ] Basic live status / route view

## Phase 2 — UAC Direct

- [ ] Extract Direct core + JNI + NOTICE/LICENSE from UAC-SNI-Spoofer-Android
- [ ] Wire as selectable engine
- [ ] Support VPN Gate / RiseupVPN / Psiphon exits where feasible

## Phase 3 — Tor + WebTunnel

- [ ] Bundle Tor + WebTunnel
- [ ] Process management + bridge list path
- [ ] Engine selector entry

## Phase 4 — Foxy (PR #26) — Experimental

- [ ] Port Fxa / Guardian / H2 session pieces (or equivalent)
- [ ] Mark experimental + Mozilla ToS note

## Phase 5 — Windows

- [ ] Decide base (UAC-SNI-Spoofer-Windows fork vs thin wrapper)
- [ ] Premium list + FreeGate awareness
- [ ] Xray + UAC PoW parity where possible

## Phase 6 — Polish

- [ ] Unified diagnostics
- [ ] Optional WASM shared module spike (see docs/WASM-RUNTIMES.md)
- [ ] CI + license audit

---

## Session notes

### 2026-12-12 — Initial handoff
- Created repo + HANDOFF + TASKS + AGENTS.

### 2026-12-12 — Ponytail session
- Installed ponytail skill.
- Documented real Tartarus-Portal submodules and scripts (Phase 0 partial).
- Added minimal `engines/` layout note. No full tree import yet (network/time).
- Next: actually place Tartarus-Portal under `android/` and wire a do-nothing engine selector stub.
