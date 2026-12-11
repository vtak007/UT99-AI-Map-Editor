# UT99 AI Map Editor — Project Instructions

Toolkit and Claude Code skill to diagnose and repair broken UT99 maps, modify maps, and finish
incomplete ones, for the FMJ server: 469f RC5, ACE 1.4g, **Deathmatch only**, IG+ next-netcode
`6fb37fce`. The user is new to UnrealEd 2, so map work goes through deterministic Python tools
plus step-by-step UnrealEd instructions. Use the `ut99-mapper` skill
(`.claude/skills/ut99-mapper/`) for any map task, and `UT99-Master-Developer` for wider
engine/server questions.

## Key Files

| File | Purpose |
|---|---|
| `ut99map/__main__.py` | CLI entry: `python -m ut99map <cmd>` (argparse, one `cmd_*` per command) |
| `ut99map/unrpkg.py` | Package reader (header, names, imports, exports, GUID); `patch_class_imports` binary patcher |
| `ut99map/classindex.py` | Which installed `.u` defines each class (cached in `work/.classindex.json`) |
| `ut99map/t3d.py` | Lossless T3D parser/writer (`T3D`, `Actor`, `Block`) |
| `ut99map/audit.py` | `deps`, `inventory`, `audit_t3d` checks |
| `ut99map/ucc.py` | UCC wrappers: `export_t3d`, `loadtest` |
| `ut99map/logscan.py` | Raw server-log scan; `classify` assigns fault classes A–F |
| `ut99map/edits.py` | `remap_t3d`, `fix_class_imports`, `gen_actors`, `append_actors` |
| `ut99map/safety.py` | `check_output`: output-path and new-map-name guards |
| `ut99map/tables.py` | DMMutator Unreal 1→UT table, nav/inventory class sets, cosmetic-package hints |
| `ut99map/config.py` | Paths (UT install, raw logs, project folders), `FMJ_MUTATORS` |
| `tests/test_toolkit.py` | `python -m unittest` suite (skips tests whose maps are absent) |
| `.claude/skills/ut99-mapper/SKILL.md` | Triage flow, repair playbooks A–E, DM completion playbook, deployment rules |
| `.claude/skills/ut99-mapper/references/` | Error catalogue, UnrealEd how-to, T3D notes, Unreal 1→UT class table |
| `maps/originals/` | Untouched input maps (gitignored, never modified) |
| `work/<MapName>/` | T3D exports, UCC logs, intermediate files (gitignored) |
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
- Diagnose from the raw log and the map file; treat the daily AI analyses as leads only.
- UCC cannot take a `log=` path containing spaces: `ucc.py` logs to the temp folder and copies
  the log into `work/`. Keep it that way, or results silently show 0 warnings.
