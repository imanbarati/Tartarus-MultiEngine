# Tartarus MultiEngine

Unified multi-engine client that merges:

- **Tartarus Portal** (PattNG / v2rayNG base + Premium servers + FreeGate SoftEther)
- Engines from **UAC-SNI-Spoofer-Android** (Xray, Tor, UAC PoW, UAC Direct, Foxy)
- Windows support (based on UAC-SNI-Spoofer-Windows + Tartarus features)

> **Status:** Scaffold + detailed handoff + ordered task list.  
> Full engine integration is **not** finished. This repo exists so future work (human or AI) can continue cleanly.

## Start here (for humans and AIs)

1. Read **[HANDOFF.md](HANDOFF.md)** — full context and architecture.
2. Read **[AGENTS.md](AGENTS.md)** — how future agents should work.
3. Follow **[docs/TASKS.md](docs/TASKS.md)** — ordered checklist. Always pick the highest unchecked item you can finish.

## Sources

| Project | Role |
|---------|------|
| [Tartarus-Portal](https://github.com/imanbarati/Tartarus-Portal) | UI shell, Premium + FreeGate |
| [UAC-SNI-Spoofer-Android](https://github.com/Floxu1/UAC-SNI-Spoofer-Android) | Multi-engine donor (incl. [PR #26 Foxy](https://github.com/Floxu1/UAC-SNI-Spoofer-Android/pull/26)) |
| [UAC-SNI-Spoofer-Windows](https://github.com/Floxu1/UAC-SNI-Spoofer-Windows) | Windows base |

## License

See [docs/LICENSING.md](docs/LICENSING.md). Base is GPL-3.0; several engines bring additional licenses (MPL, AGPL, Apache-2.0). Do a full audit before any public binary release.

---

*Created as a clean handoff point so development can continue across sessions without losing context.*
