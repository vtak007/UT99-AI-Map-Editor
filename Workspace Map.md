---
title: UT99 AI Map Editor — Workspace Map
type: workspace-map
project: UT99 AI Map Editor
path: D:\Dropbox\Computing1\BatchFiles_Scripts\Claude Projects\UT99\UT99 AI Map Editor
repo: vtak007/UT99-AI-Map-Editor (public)
tags: [workspace-map, ut99, map-editor]
---

# 🗺️ UT99 AI Map Editor — Workspace Map

> [!NOTE]
> **What this is:** a stdlib Python toolkit (`ut99map`) plus a Claude Code skill (`ut99-mapper`).
> Claude uses them to read UT99 map packages and T3D exports, diagnose faults from the raw server
> logs, and write repaired or completed maps, which the user builds and saves in UnrealEd 2.2.

Files: see the **Key Files** table in `CLAUDE.md`. Features and usage: `README.md`.
Root causes and change log: `MEMORY.md`. Open work: `open-items.md`.

> [!WARNING]
> Map packages (`*.unr`, `*.utx`, …), T3D exports and the log analyses (player names) are
> gitignored and must stay out of the repo.

## Module map

| Layer | Module | Key symbols |
|---|---|---|
| CLI | `ut99map/__main__.py` | `main`, `cmd_deps`, `cmd_logscan`, `cmd_audit`, `cmd_loadtest`, `cmd_fix_imports`, `_resolve_map` |
| Binary packages | `ut99map/unrpkg.py` | `read_package`, `Package.imported_classes`, `Package.embedded`, `patch_class_imports`, `package_import_ref` |
| Class lookup | `ut99map/classindex.py` | `load`, `package_defines`, `is_native` |
| Text maps | `ut99map/t3d.py` | `T3D.load`/`save`/`actors`, `Actor.props`/`vector`/`set_class`/`drop_props`, `actor_block_text` |
| Checks | `ut99map/audit.py` | `deps`, `inventory`, `audit_t3d`, `_foreign_in_deps` |
| Engine | `ut99map/ucc.py` | `export_t3d`, `loadtest`, `warnings_in`, `_log_path` |
| Logs | `ut99map/logscan.py` | `scan`, `classify` |
| Edits | `ut99map/edits.py` | `fix_class_imports`, `remap_t3d`, `gen_actors`, `append_actors` |
| Guards / data | `safety.py`, `tables.py`, `config.py` | `check_output`; `UNREAL1_TO_UT`, `INVENTORY`, `ROUTE_CLASSES`; `FMJ_MUTATORS`, `find_package_file` |

```mermaid
flowchart LR
  CLI[__main__] --> AU[audit] & LS[logscan] & UC[ucc] & ED[edits]
  AU --> PK[unrpkg] & CI[classindex] & T3[t3d]
  ED --> PK & CI & T3 & SF[safety]
  CI --> PK
```

## Data flow

```mermaid
flowchart LR
  L[Raw server logs] --> T[logscan]
  O[maps/originals/*.unr] --> D[deps / inventory]
  O -->|UCC batchexport| X[work/Map/Map.t3d] --> A[audit]
  O -->|UCC server| LT[loadtest]
  O --> F[fix-imports] --> P[output/*.unr]
  X --> R[remap / gen] -->|UnrealEd paste or import, Build, Save As| P
  P --> S[FMJ server Maps + redirect]
```

## Data stores

| Piece | Where | Note |
|---|---|---|
| Class index cache | `work/.classindex.json` | Rebuilt when any `System\*.u` changes (mtime signature) |
| Per-map work | `work/<Map>/` | `<Map>.t3d`, `export.log`, `loadtest.log` |
| UCC temp logs | `%TEMP%\ut99map-*.log` | Copied into `work/` then deleted |

## External pieces (outside the repo)

| Piece | Location |
|---|---|
| UT99 469 install, UnrealEd 2.2, UCC | `C:\UnrealTournament` (`System\UnrealEd.exe`, `System\UCC.exe`) |
| Raw server logs | `D:\Dropbox\Gaming\UTLogs\ServerLogs\Raw Server Logs\` (written by the UT99 ServerLog Analyzer project) |
| Daily log analyses | `D:\Dropbox\Gaming\UTLogs\ServerLogs\` |

## Git

Remote `origin` = `https://github.com/vtak007/UT99-AI-Map-Editor` (**public**: keep maps, exports and
log analyses out). Work goes on feature branches; merging to `main` and pushing wait for testing,
the doc update and an explicit go-ahead.

## Working notes

Run `python -m ut99map <cmd>` and `python -m unittest` from the project root.

| I want to… | Go to |
|---|---|
| Add a CLI command | `__main__.main` (subparser) + a `cmd_*` function |
| Change how a log line is classified | `logscan.classify` |
| Add an audit check | `audit.audit_t3d` and its printout in `cmd_audit` |
| Change the server mutator chain for loadtest | `config.FMJ_MUTATORS` |
| Change output-name rules | `safety.check_output` |
