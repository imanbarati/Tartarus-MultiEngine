# Build Notes

## Upstream Tartarus-Portal (`my-releases`)

Key submodules (from `.gitmodules`):

| Path | URL |
|------|-----|
| AndroidLibXrayLite | https://github.com/patterniha/AndroidLibXrayLite |
| hev-socks5-tunnel | https://github.com/heiher/hev-socks5-tunnel |
| aether | https://github.com/patterniha/Aether.git (branch main) |
| V2rayNG/openvpn | https://codeberg.org/eduVPN/ics-openvpn.git |
| V2rayNG/softether | https://github.com/hoang-rio/SoftEther-Android-Module.git |

Known scripts in upstream root (names only; expand when tree is fully local):
- `compile-aether.sh`
- `compile-hevtun.sh`
- `compile-psiphon.sh`
- `compile-pt.sh`
- `fetch-psiphon-servers.sh`

## How to bring upstream in (one command)

```bash
git submodule add -b my-releases https://github.com/imanbarati/Tartarus-Portal.git android/tartarus-portal
# or copy the tree if you prefer no submodule
```

Primary product flavor: **arm64-v8a**.
