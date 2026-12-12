# AGENTS.md — Instructions for AI / future developers

You are continuing work on **Tartarus-MultiEngine**.

## Primary sources of truth (read in this order)
1. **HANDOFF.md** — full context, architecture, risks, phase plan
2. This file (**AGENTS.md**) — how you should behave and what to do next
3. **docs/TASKS.md** — ordered checklist of concrete work items
4. **docs/ENGINE-MATRIX.md** and **docs/LICENSING.md**

## Your role
- Prefer small, verifiable increments over big incomplete rewrites.
- Always update the relevant docs (especially TASKS.md and ENGINE-MATRIX.md) when you finish a step.
- Never claim an engine is “done” unless it can actually connect on a real device/network and the code is committed.
- Respect licenses. If you touch AGPL components, keep NOTICE files and document it.
- When in doubt, ask the human or leave a clear `// TODO(agent):` comment + note in TASKS.md.

## Hard constraints
- Do not remove FreeGate (SoftEther) or Premium server features from Tartarus-Portal.
- Do not break the existing Xray / PattNG path while adding new engines.
- Prefer process isolation or careful library lifecycle management for heavy native cores.
- Foxy (Mozilla path) is experimental — keep it behind a clear flag and document ToS risk.

## Recommended working style
1. Start every session by reading HANDOFF.md + TASKS.md.
2. Pick the highest-priority unchecked item in TASKS.md that you can finish in the current context window.
3. Make the change, test what you can, commit with a clear message.
4. Mark the task done in TASKS.md and note any new follow-ups.
5. If you run out of context, stop and leave a short “Session note” at the bottom of TASKS.md.

## Repo layout (target)
```
Tartarus-MultiEngine/
├── AGENTS.md                 ← you are here
├── HANDOFF.md
├── README.md
├── docs/
│   ├── TASKS.md              ← ordered work items
│   ├── ENGINE-MATRIX.md
│   └── LICENSING.md
├── android/                  ← main Android app (start from Tartarus-Portal)
├── windows/                  ← Windows client
├── cores/                    ← shared native artifacts / submodules
└── scripts/
```

When the tree is still mostly empty, your first job is Phase 0 in TASKS.md.
