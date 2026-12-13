# Tartarus MultiEngine

A unified multi-engine client project combining the Tartarus-Portal feature set with engines from UAC-SNI-Spoofer-Android and a Windows desktop client.

> **Current status:** the Windows FreeGate page and VPN Gate OpenVPN/Mihomo backend are being integrated from the pinned Auto Sub feed. This is a working-source integration, not yet a verified Windows release. Native SoftEther on Windows and the Tartarus Premium catalogue remain outstanding. Android's native SoftEther engine already exists in Tartarus-Portal; the live VPN Gate feed integration is being added there separately.

## Project components

- **Android base:** [Tartarus-Portal](https://github.com/imanbarati/Tartarus-Portal), branch `my-releases`.
- **Android engine donor:** [UAC-SNI-Spoofer-Android](https://github.com/Floxu1/UAC-SNI-Spoofer-Android).
- **Windows client:** [UAC-SNI-Spoofer-Windows](https://github.com/Floxu1/UAC-SNI-Spoofer-Windows), pinned under `windows/client`.

The pinned Windows code includes Xray/Patterniha, UAC PoW (Aether/WARP + Psiphon), UAC Direct and Tor. The Tartarus Windows overlay adds the VPN Gate Auto Sub generator, a checksum-pinned Mihomo runtime and a dedicated FreeGate page using the OpenVPN/Mihomo backend. It does not claim to implement the native SoftEther VPN Client on Windows. The Premium catalogue and Foxy remain outstanding.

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

The Windows GitHub Actions workflow builds and tests portable, MSI and setup packages on pull requests and pushes to `main`. The current failure was traced to an empty PyInstaller `--distpath`; the new wrapper passes explicit paths and runs FreeGate regression tests before packaging. The corrected build still needs a successful Windows Actions run. A tag matching the Windows client version (currently `v1.1.4`) publishes the packages as a GitHub Release in this repository. See [docs/BUILD.md](docs/BUILD.md).

## Licensing

The project combines GPL-3.0, MPL-2.0, AGPL-3.0 and other third-party components. Preserve upstream licenses and notices. Do not distribute binaries until the applicable notices and source-offer requirements have been reviewed. See [docs/LICENSING.md](docs/LICENSING.md).

---

*Keep the engine matrix and task list synchronized with every port.*
