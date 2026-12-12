# Engine: UAC PoW (Aether + Psiphon)

**Priority:** Phase 1 (highest after foundation)

## What exists upstream (Tartarus-Portal)
- `aether` submodule → https://github.com/patterniha/Aether.git
- `scripts/compile-aether.sh` (also copied to MultiEngine `scripts/`)
- `compile-psiphon.sh` / `fetch-psiphon-servers.sh`

## Port steps (do in order)
1. `git submodule add -b main https://github.com/patterniha/Aether.git aether`
2. `git submodule update --init --recursive`
3. Set `NDK_HOME`, run `bash scripts/compile-aether.sh` → produces `libs-aether/<abi>/libaether.so`
4. Wire `libaether.so` into the Android app the same way Tartarus-Portal / UAC does (native binary started from app files dir or packaged as executable).
5. Implement `TunnelEngine` for `EngineId.UAC_POW`:
   - start: launch aether with WARP/MASQUE + hand Psiphon through it (mirror UAC-SNI-Spoofer-Android flow)
   - stop: kill process cleanly
   - status: connected + optional exit country/IP
6. Register in `EngineRegistry` and add one entry in the engine picker UI.

## Do not
- Rewrite aether. Use the existing binary + config surface.
- Own the TUN inside this engine; host VpnService already owns it.
