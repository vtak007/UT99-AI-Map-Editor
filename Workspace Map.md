---
title: UT99 AI Map Editor — Workspace Map
type: workspace-map
project: UT99 AI Map Editor
path: D:\Dropbox\Computing1\BatchFiles_Scripts\Claude Projects\UT99\UT99 AI Map Editor
repo: local only (no remote)
tags: [workspace-map, ut99, map-editor]
---

# 🗺️ UT99 AI Map Editor — Workspace Map

> [!NOTE]
> **What this is:** a Python command-line toolkit plus a Claude Code skill. Claude uses them to read UT99 map
> packages and T3D exports, diagnose the faults that server logs report, and write repaired or
> completed maps that the user then imports and builds in UnrealEd 2.2.

Files: see the **Key Files** table in `CLAUDE.md`. Features and usage: `README.md`.
Root causes and change log: `MEMORY.md`. Open work: `open-items.md`.

> [!WARNING]
> Map packages (`*.unr`, `*.utx`, …), T3D exports and the log analyses (player names) are
> gitignored and must stay out of the repo.

## Anatomy / module map

The toolkit is not built yet. Package `ut99map/` (stdlib Python) and skill
`.claude/skills/ut99-mapper/` are scaffolded only. This section will be filled in when the toolkit lands.

## Data flow

```mermaid
flowchart LR
  L[Raw server logs] --> T[Triage: logscan + deps]
  O[maps/originals/*.unr] --> T
  O -->|UnrealEd File > Export| X[work/Map/*.t3d]
  X --> A[audit / remap / gen]
  A --> N[work/Map/*_fixed.t3d]
  N -->|UnrealEd Import, Build, Save As new name| P[output/*.unr]
  P --> S[FMJ server Maps + redirect]
```

## External pieces (outside the repo)

| Piece | Location |
|---|---|
| UT99 469 install, UnrealEd 2.2, UCC | `C:\UnrealTournament` (`System\UnrealEd.exe`, `System\UCC.exe`) |
| Raw server logs | `D:\Dropbox\Gaming\UTLogs\ServerLogs\Raw Server Logs\` (written by the sibling UT99 ServerLog Analyzer project) |
| Daily log analyses | `D:\Dropbox\Gaming\UTLogs\ServerLogs\` |

## Git

Local repo, no remote. Work goes on feature branches; merging to `main` waits for testing and the
doc update.
