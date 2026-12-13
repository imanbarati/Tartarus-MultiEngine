# Tartarus MultiEngine

A unified multi-engine client project combining the Tartarus-Portal feature set with engines from UAC-SNI-Spoofer-Android and a Windows desktop client.

> **Current status:** Windows FreeGate now includes a native SoftEther/vpncmd full-tunnel backend (requires the official SoftEther VPN Client installed once) and an OpenVPN/Mihomo proxy fallback, both fed by the pinned VPN Gate Auto Sub generator. The Android base already has native SoftEther; its direct live Auto Sub feed is in Tartarus-Portal PR #1. Neither new integration is yet confirmed by a successful build or real-device/network test.

## Project components

- **Android base:** [Tartarus-Portal](https://github.com/imanbarati/Tartarus-Portal), branch `my-releases`.
- **Android engine donor:** [UAC-SNI-Spoofer-Android](https://github.com/Floxu1/UAC-SNI-Spoofer-Android).
- **Windows client:** [UAC-SNI-Spoofer-Windows](https://github.com/Floxu1/UAC-SNI-Spoofer-Windows), pinned under `windows/client`.

The pinned Windows code includes Xray/Patterniha, UAC PoW (Aether/WARP + Psiphon), UAC Direct and Tor. The Tartarus Windows overlay adds the VPN Gate Auto Sub generator, native SoftEther through the installed Windows VPN Client/vpncmd, and a checksum-pinned Mihomo OpenVPN fallback. Native SoftEther creates a Windows virtual adapter/full-tunnel route; the fallback only sets WinINET proxy settings. The Premium catalogue and Foxy remain outstanding.

## Start here (for humans and AIs)

1. Read [HANDOFF.md](HANDOFF.md) for the architecture and integration history.
2. Read [AGENTS.md](AGENTS.md) for contribution rules.
3. Follow [docs/TASKS.md](docs/TASKS.md) and keep the roadmap cumulative.
4. Read [windows/README.md](windows/README.md) for Windows build and release instructions.

## Windows build

Initialize the pinned source and build on Windows 10/11 x64:

```powershell
git submodule update --init --recursive
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\build-windows.ps1
```

The Windows GitHub Actions workflow builds and tests portable, MSI and setup packages on pull requests and pushes to `main`. Two Windows build failures were diagnosed and fixed in the overlay: an empty PyInstaller `--distpath`, followed by a page-map anchor mismatch while applying the FreeGate patch. The corrected overlay now includes tests for the native SoftEther command builder and fallback controller; the latest Windows Actions run still needs to confirm it. A tag matching the Windows client version (currently `v1.1.4`) publishes the packages as a GitHub Release in this repository. See [docs/BUILD.md](docs/BUILD.md).

## Additional upstream clients and engines

These full source folders are pinned as submodules under `vendors/`; initialize them and SniMirage's nested Xray dependency with `git submodule update --init --recursive`.

| Folder | Upstream revision | Purpose |
|---|---|---|
| `vendors/spvpn` | [pepsitman/spvpn@a579a331eb28](https://github.com/pepsitman/spvpn) | Release catalogue and `latest.json`; all 22 release asset inventories and SHA-256 digests are indexed in [UPSTREAM-RELEASES.json](docs/UPSTREAM-RELEASES.json). |
| `vendors/usque-app` | [imanbarati/usque-app@f0358c563892](https://github.com/imanbarati/usque-app) | Full Windows/macOS/Linux/Android WARP-compatible client source (MIT). |
| `vendors/SniMirage` | [parsa222/SniMirage v3.6.1](https://github.com/parsa222/SniMirage/releases/tag/v3.6.1) | Linux SNI-middleware-evasion research PoC (MIT), with nested Xray-core submodule. |

SpVPN's large platform archives stay on their upstream release page rather than being duplicated into Git history. Use `scripts/fetch-spvpn-release.ps1 -Version <tag>` to download a selected version into `vendors/spvpn/release-assets/` with SHA-256 verification. The SpVPN source repository itself is a release index, not the application source, and no LICENSE file was present in its inspected tree; do not redistribute those binaries until terms are confirmed.

## Licensing

The project combines GPL-3.0, MPL-2.0, AGPL-3.0 and other third-party components. Preserve upstream licenses and notices. Do not distribute binaries until the applicable notices and source-offer requirements have been reviewed. See [docs/LICENSING.md](docs/LICENSING.md).

---

*Keep the engine matrix and task list synchronized with every port.*
