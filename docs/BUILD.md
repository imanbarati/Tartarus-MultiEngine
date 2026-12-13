# Build Notes

## Android — Tartarus-Portal

The Android app remains sourced from [Tartarus-Portal](https://github.com/imanbarati/Tartarus-Portal), branch `my-releases`.

Key submodules from its `.gitmodules`:

| Path | URL |
|------|-----|
| AndroidLibXrayLite | https://github.com/patterniha/AndroidLibXrayLite |
| hev-socks5-tunnel | https://github.com/heiher/hev-socks5-tunnel |
| aether | https://github.com/patterniha/Aether.git (branch main) |
| V2rayNG/openvpn | https://codeberg.org/eduVPN/ics-openvpn.git |
| V2rayNG/softether | https://github.com/hoang-rio/SoftEther-Android-Module.git |

Known upstream scripts include `compile-aether.sh`, `compile-hevtun.sh`, `compile-psiphon.sh`, `compile-pt.sh` and `fetch-psiphon-servers.sh`.

## Windows x64 — desktop port

The Windows app is pinned as the `windows/client` submodule at commit:

```
c0a4bd92ccc302f18914a53f304f9fbd17581f57
```

The VPN Gate generator is pinned as `windows/vpngate/auto-sub` at commit `32099b1dc2ddf9f227c5c6f16af9428885c9b6ba`. Its source and MIT license are copied into the packaged client by `scripts/apply-windows-freegate.py`.

The **native SoftEther backend** requires the official Windows SoftEther VPN Client to be installed once. The app locates `vpncmd.exe` under the standard Program Files directories (or `SOFTETHER_VPNCMD`), starts the `sevpnclient` service if needed, and manages its own virtual adapter and VPN Gate connection profile. The FreeGate page links to the [official VPN Gate Windows setup guide](https://www.vpngate.net/en/howto_softether.aspx). Adapter creation may prompt for driver installation and requires administrator privileges. The SoftEther client is not bundled by this repository.

Mihomo v1.19.35 is downloaded from the official release archive by `windows/freegate/install-vpngate.ps1`; its archive SHA-256 is pinned in that script. The GPL-3.0 license is included in the runtime and source package.

### Local prerequisites

Windows 10/11 x64, Python 3.12, Git, Go matching `windows/client/pow_helper/go.mod`, Rust stable for `x86_64-pc-windows-msvc`, Visual Studio Build Tools with MSVC and the Windows SDK, CMake, NASM, LLVM/libclang, .NET 8 and WiX Toolset 6.0.2. The Windows GitHub-hosted runner supplies most tools; the workflow explicitly installs NASM and WiX.

### Local build

```powershell
git submodule update --init --recursive
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\build-windows.ps1
```

Optional: pass `-UsePreparedEngines` to skip native engine preparation only when the required engine files already exist under `windows/client/bin`.

The wrapper validates both source pins, copies the Auto Sub generator and MIT notice into the client, applies the FreeGate UI plus SoftEther and Mihomo controllers, and runs regression tests for both backends. It then installs Mihomo with a checksum check, rewrites only the updater URL to `imanbarati/Tartarus-MultiEngine`, and invokes the release script using explicit absolute paths. The PowerShell build wrapper now validates non-empty paths and sends a PyInstaller argument array, fixing the previously observed empty `--distpath` failure. Resulting packages are written to `windows/client/github_release/`:

- `UAC-Spoofer-Windows-Portable.zip`
- `UAC-Spoofer-Windows-Setup.msi`
- `UAC-Spoofer-Windows-Setup.exe`
- versioned source ZIP
- `SHA256SUMS.txt` and `release-manifest.json`

### Continuous integration and release

`.github/workflows/windows-build.yml` builds on PRs and pushes to `main`, runs the upstream packaging/update/installer tests, then uploads a workflow artifact.

To publish a release, push a tag matching `windows/client/uac_desktop/__init__.py` (currently `v1.1.4`):

```powershell
git tag v1.1.4
git push origin v1.1.4
```

The workflow creates the GitHub Release and attaches portable, MSI, setup, source and checksum assets. Build artifacts are not code-signed; users should verify the published SHA-256 manifest.

The earlier Windows Actions run failed at PyInstaller because PowerShell passed an empty `--distpath`. The updated build overlay fixes the path forwarding and adds controller tests. A successful rerun plus Windows 10/11 live VPN Gate smoke tests are still required before calling this port release-ready.

Windows FreeGate now has a native SoftEther option (full tunnel using the externally installed SoftEther VPN Client) and a separate OpenVPN/Mihomo proxy-only fallback. Both still require a successful Windows Actions run and live Windows 10/11 connection tests before being called release-ready.

## Android product flavor

Primary Android product flavor: **arm64-v8a**.
