# Licensing Notes (draft)

**Do not distribute binaries until this is fully reviewed.**

- Tartarus-Portal / PattNG / v2rayNG lineage → **GPL-3.0**
- Xray-core → **MPL-2.0**
- SoftEther Android module → **Apache-2.0**
- UAC Direct core & certain Aether contributions → **AGPL-3.0-only** (see UAC THIRD_PARTY_NOTICES and core/direct/NOTICE.md)
- Psiphon, Tor, hev-socks5-tunnel → check their respective licenses
- Foxy → depends on Firefox Accounts / Mozilla VPN infrastructure; review Mozilla ToS before shipping

Recommended actions:
1. Keep all original NOTICE and LICENSE files.
2. Add a top-level THIRD_PARTY_NOTICES.md that aggregates everything.
3. If AGPL components are retained, the whole distributed app may need to be offered under AGPL-compatible terms and source must be available.
4. Consider making AGPL engines optional / separately downloadable modules.
