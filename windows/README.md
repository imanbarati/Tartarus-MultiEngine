# Tartarus MultiEngine — Windows client

The Windows desktop client is sourced from [Floxu1/UAC-SNI-Spoofer-Windows](https://github.com/Floxu1/UAC-SNI-Spoofer-Windows), pinned as the `windows/client` Git submodule.

**Pinned upstream revision:** `c0a4bd92ccc302f18914a53f304f9fbd17581f57` (2026-12-12).

This is a deliberate source pin, not a floating branch checkout. Update the gitlink only after reviewing upstream changes and confirming that its build/release workflow still passes.

## Included Windows engines

The pinned Windows codebase contains the desktop UI and packaging/build path for:

- Xray + Patterniha SNI path
- UAC PoW (Aether/WARP + Psiphon)
- UAC Direct
- Tor

The Tartarus Android app's Premium server catalogue and FreeGate/SoftEther integration are **not yet ported to Windows**. Foxy is also not included in this Windows build. The engine matrix tracks these gaps.

## Build locally

Use Windows 10/11 x64 with Python 3.12, Git, Go (version from `windows/client/pow_helper/go.mod`), Rust/MSVC, Visual Studio Build Tools + Windows SDK, NASM, LLVM/libclang, .NET 8 and WiX Toolset 6.0.2.

From a PowerShell session:

```powershell
git submodule update --init --recursive
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\build-windows.ps1
```

The build produces portable ZIP, MSI installer, setup EXE, source ZIP, release manifest and SHA-256 checksums in `windows/client/github_release/`.

The wrapper redirects the in-app update checker to this repository so installed builds look for releases here rather than the upstream donor repository.

## GitHub Actions

- Pull requests and pushes to `main` build and test the Windows x64 packages, then upload them as a workflow artifact.
- Pushing a version tag matching the pinned app version (currently `v1.1.4`) builds the same packages and publishes a GitHub Release here.
- The packaged binaries are currently unsigned. SHA-256 checksums are generated for verification.

To publish after merging the port and confirming the build, create and push the matching tag:

```powershell
git tag v1.1.4
git push origin v1.1.4
```

Before the next release, update the upstream submodule revision and confirm the app version in `windows/client/uac_desktop/__init__.py`; the pushed tag must match that version exactly.
