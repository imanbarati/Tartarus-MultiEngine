# Build Notes (to be expanded)

## Current known pieces from Tartarus-Portal

Scripts that already exist in the upstream Tartarus-Portal tree:
- `compile-aether.sh`
- `compile-hevtun.sh`
- `compile-psiphon.sh`
- `compile-pt.sh`
- `fetch-psiphon-servers.sh`

Submodules / related:
- `aether`
- `hev-socks5-tunnel`
- `AndroidLibXrayLite`
- V2rayNG tree

## Target Android product flavors
- Primary: `arm64-v8a`
- Secondary: `armeabi-v7a`, `x86_64` (emulator)

## Windows
TBD after Phase 5 decision (likely Python/PySide6 + native helpers, or a more modern stack).

## Agent instruction
When you first import Tartarus-Portal, immediately expand this file with the exact commands that produce a working debug APK.
