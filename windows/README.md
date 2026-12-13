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

The Tartarus Windows overlay adds a dedicated **FreeGate / VPN Gate** page with two explicitly separate backends:

- **SoftEther (default):** native VPN Gate protocol through the official Windows SoftEther VPN Client and `vpncmd`. Tartarus creates a dedicated virtual adapter and connection profile, connects to the `vpngate` hub over TCP 443, and checks that the public exit IP changes. This is the full-tunnel option. Install the official SoftEther VPN Client once using the [VPN Gate Windows guide](https://www.vpngate.net/en/howto_softether.aspx); the FreeGate page has a button to open it. Driver installation needs Windows administrator permission.
- **OpenVPN / Mihomo (fallback):** uses the upstream Auto Sub Mihomo pool and sets the WinINET system proxy only after a real traffic probe. It is proxy mode, not a system-wide TUN.

The Tartarus Premium server catalogue and Foxy remain outstanding.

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
- The packaged binaries are currently unsigned. SHA-256 checksums are generated for verification. Native SoftEther uses the separately installed VPN Client service and virtual network adapter. OpenVPN/Mihomo uses a local HTTP/SOCKS mixed proxy, changes WinINET only after a real outbound traffic check, and restores the previous proxy state on disconnect.

VPN Gate nodes are independently operated volunteer relays; do not treat them as trusted exits or use them for sensitive traffic. Third-party notices and the Mihomo GPL-3.0 license ship with the source/runtime package. The SoftEther client is an external prerequisite and is not bundled by Tartarus.

To publish after merging the port and confirming the build, create and push the matching tag:

```powershell
git tag v1.1.4
git push origin v1.1.4
```

Before the next release, update the upstream submodule revision and confirm the app version in `windows/client/uac_desktop/__init__.py`; the pushed tag must match that version exactly.
