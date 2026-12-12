# Tartarus MultiEngine

Unified multi-engine client that merges:

- **Tartarus Portal** (PattNG / v2rayNG base + Premium servers + FreeGate SoftEther)
- Engines from **UAC-SNI-Spoofer-Android** (Xray, Tor, UAC PoW, UAC Direct, Foxy)
- Windows support (based on UAC-SNI-Spoofer-Windows + Tartarus features)

> **Status:** Scaffold + detailed handoff only. Full engine integration is in progress.

## Start here

Read **[HANDOFF.md](HANDOFF.md)** first. It contains:

- Architecture recommendations
- Engine matrix
- Phased implementation plan
- Licensing notes
- Concrete next commands

## Sources

| Project | Role |
|---------|------|
| [Tartarus-Portal](https://github.com/imanbarati/Tartarus-Portal) | UI shell, Premium + FreeGate |
| [UAC-SNI-Spoofer-Android](https://github.com/Floxu1/UAC-SNI-Spoofer-Android) | Multi-engine donor (incl. [PR #26 Foxy](https://github.com/Floxu1/UAC-SNI-Spoofer-Android/pull/26)) |
| [UAC-SNI-Spoofer-Windows](https://github.com/Floxu1/UAC-SNI-Spoofer-Windows) | Windows base |

## License

See HANDOFF.md § licensing. Base Tartarus-Portal is GPL-3.0; several engines bring additional licenses (MPL, AGPL, Apache-2.0).

---

*This repository was created as a clean handoff point so work can continue without losing context.*
