# Vendored upstream integrations

The superproject pins the source revision of every imported project in its Git tree. Their remotes are defined in `.gitmodules`.

| Folder | Upstream | Pinned revision | License/status |
|---|---|---|---|
| `vendors/spvpn` | https://github.com/pepsitman/spvpn | `a579a331eb28d91ba934bc4ac801a06e33b6ef8e` (`main`) | Release catalogue; no LICENSE file found in the repository tree. |
| `vendors/usque-app` | https://github.com/imanbarati/usque-app | `f0358c5638929e7ad76565fcbdf3a38270498bda` (`main`) | MIT; full Windows/macOS/Linux/Android client source. |
| `vendors/SniMirage` | https://github.com/parsa222/SniMirage | `v3.6.1` (`f941cf61682e8c261436fbd09afb81282bae40df`) | MIT; Linux research PoC; nested Xray-core submodule. |

## Fetch the sources

```bash
git submodule update --init --recursive
```

Recursive initialization is required for `vendors/SniMirage/xray-core` (upstream branch `Decoy222`, pinned commit `61d5191bb999c9b79d73a06d6889127cbec4e8ac`).

## Integration boundaries

- **SpVPN:** its Git repository contains only `README.md` and `latest.json`; app binaries are published separately. [UPSTREAM-RELEASES.json](UPSTREAM-RELEASES.json) indexes all 22 releases, each asset's URL, byte size and upstream GitHub SHA-256 digest. `scripts/fetch-spvpn-release.ps1` downloads a selected release and verifies each digest. Because the inspected source tree had no LICENSE file, do not redistribute these binaries until their terms are confirmed.
- **Usque:** the imported source describes an unofficial WARP-compatible client for Windows, macOS, Linux, Android and Android TV, with Rust MASQUE, TUN/local proxies and chain-proxy options. It is not affiliated with Cloudflare. The source is MIT-licensed; any future adapter still needs isolated credential storage, lifecycle, route, DNS, leak and disconnect tests.
- **SniMirage:** the imported v3.6.1 source is a Linux kernel-behavior proof of concept. It is not a portable VPN engine. Keep any future integration opt-in, Linux-only, version-checked and isolated behind safe rollback.

The vendor imports do not join the Windows client packaging build by default. Keep the existing Windows CI independent from other upstream toolchains.
