# Ordered Tasks for Tartarus-MultiEngine

Check items off as they are completed. Keep this file the single source of “what’s next”.

---

## Phase 0 — Foundation (do first)

- [ ] Clone / copy Tartarus-Portal (`my-releases` branch) into `android/` (or as submodule).
- [ ] List every existing submodule and compile script; document them in a short `docs/BUILD.md`.
- [ ] Create top-level `THIRD_PARTY_NOTICES.md` skeleton that will later hold all licenses.
- [ ] Confirm GPL-3.0 baseline and note AGPL risk from UAC Direct / Aether contributions.
- [ ] Update ENGINE-MATRIX.md to reflect actual current state after import.

## Phase 1 — UAC PoW / Aether (highest value next)

- [ ] Make aether compile cleanly for arm64-v8a (extend existing `compile-aether.sh` if needed).
- [ ] Port or re-implement the Psiphon-over-WARP/MASQUE connect path from UAC-SNI-Spoofer-Android.
- [ ] Add engine selector UI entry for “UAC PoW” (settings + connect screen).
- [ ] Country / Auto exit selection.
- [ ] Basic live status / route view.
- [ ] Verify connection on at least one real network (or document test results).

## Phase 2 — UAC Direct

- [ ] Extract Direct core + JNI bridge + NOTICE/LICENSE from UAC-SNI-Spoofer-Android.
- [ ] Wire as a selectable engine.
- [ ] Support VPN Gate / RiseupVPN / Psiphon exit options where feasible.
- [ ] Update licensing docs.

## Phase 3 — Tor + WebTunnel

- [ ] Bundle Tor + WebTunnel support.
- [ ] Process management and bridge list update path.
- [ ] Engine selector entry + basic settings.

## Phase 4 — Foxy (PR #26) — Experimental

- [ ] Port FxaClient / GuardianClient / FoxyH2Session / HelloSplit (or equivalent).
- [ ] Firefox Accounts device flow + secure token storage.
- [ ] Local SOCKS/HTTP relay.
- [ ] UI: country/city picker, connect sheet, exit-IP dialog, RTL strings.
- [ ] Clearly mark as experimental and document Mozilla ToS risk in README + LICENSING.md.

## Phase 5 — Windows

- [ ] Decide base: fork UAC-SNI-Spoofer-Windows or start thinner wrapper.
- [ ] Port Premium server list + FreeGate awareness.
- [ ] Bring Xray + UAC PoW to parity with Android where possible.
- [ ] System proxy + optional TUN mode.
- [ ] Installer / portable build notes.

## Phase 6 — Polish & release readiness

- [ ] Unified diagnostics page across engines.
- [ ] Consistent logging.
- [ ] “Best engine for current operator” heuristic (MCI / Irancell / other).
- [ ] CI: arm64-v8a APK + (later) Windows artifact.
- [ ] Final license audit and THIRD_PARTY_NOTICES.md complete.
- [ ] Tag a first public pre-release only when at least Xray + one additional engine are solid.

---

## Session notes (append only)

### 2026-12-12 — Initial handoff
- Created repo, HANDOFF.md, ENGINE-MATRIX, LICENSING, AGENTS.md, TASKS.md.
- No application code ported yet. Next agent should start at Phase 0.
