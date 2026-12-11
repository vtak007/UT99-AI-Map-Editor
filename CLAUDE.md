# UT99 AI Map Editor — Project Instructions

Toolkit and Claude Code skill to diagnose and repair broken UT99 maps, modify maps, and finish
incomplete ones, for the FMJ server: 469f RC5, ACE 1.4g, **Deathmatch only**. The user is new to
UnrealEd 2, so map work goes through deterministic Python tools plus step-by-step UnrealEd
instructions. Use the `ut99-mapper` skill (`.claude/skills/ut99-mapper/`) for any map task, and
`UT99-Master-Developer` for wider engine/server questions.

## Key Files

| File | Purpose |
|---|---|
| `ut99map/` | Python CLI (stdlib only): `python -m ut99map <cmd>` — package reader, T3D parser/auditor, editors |
| `tests/` | `python -m unittest` suite |
| `.claude/skills/ut99-mapper/SKILL.md` | Triage flow, repair playbooks A–E, DM completion playbook, deployment rules |
| `.claude/skills/ut99-mapper/references/` | T3D format, error catalogue, Unreal 1→UT class table, UnrealEd how-to |
| `maps/originals/` | Untouched input maps (gitignored, never modified) |
| `work/<MapName>/` | T3D exports, audit reports, intermediate files (gitignored) |
| `output/` | Repaired/completed maps, always under a new filename (gitignored) |
| `reference/` | Source material; `reference/log-analyses/` is gitignored (player names) |
| `README.md` | User documentation |
| `MEMORY.md` | Root causes, ruled-out theories, conventions, change log |
| `open-items.md` | Open items and pending git actions |
| `Workspace Map.md` | Orientation |

## External locations

- UT99 install (client + UnrealEd 2.2 for 469): `C:\UnrealTournament`
- Raw server logs (from UT99 ServerLog Analyzer): `D:\Dropbox\Gaming\UTLogs\ServerLogs\Raw Server Logs\`
- Daily log analyses: `D:\Dropbox\Gaming\UTLogs\ServerLogs\FMJ Server Log Analysis <date>.md`

## Rules specific to this project

- **Never modify a file in `maps/originals/`.** Every tool writes a new file.
- **A modified map always gets a new filename** (e.g. `DM-CyberSpace-FMJ.unr`). A same-name map
  gives clients a package version mismatch; for stock maps it can never be fixed in place.
- Map packages, T3D exports and log analyses are never committed (third-party content / PII).
