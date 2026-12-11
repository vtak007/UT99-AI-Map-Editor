# UT99 AI Map Editor

Tools and a Claude Code skill for working on Unreal Tournament (UT99, 469f) maps with Claude:

- **Diagnose** map errors reported in the FMJ server logs. The tools read the raw logs and the map
  file itself, so a diagnosis rests on evidence, not on the daily AI analyses (which have been
  wrong about map faults).
- **Repair** maps, through small binary fixes or guided UnrealEd 2 steps.
- **Modify and complete** maps, starting with the unfinished `DM-Escalate-v3`.

## Requirements

- Python 3.13 (standard library only, nothing to install)
- UT99 with the OldUnreal 469 patch and UnrealEd 2.2 at `C:\UnrealTournament`
- The raw server logs archived by the UT99 ServerLog Analyzer project
- Claude Code, started in this folder

## How to use it

Ask Claude in plain words, for example:

- "Use ut99-mapper to triage DM-CyberSpace"
- "Audit DM-Escalate-v3 and list what is missing"

Claude follows the `ut99-mapper` skill: it diagnoses first, explains the cause and the proposed
fix, and waits for your go-ahead before changing anything. UnrealEd steps come as numbered
instructions.

## Commands (run from this folder)

`python -m ut99map <command>`; add `--json` for machine-readable output.

| Command | What it does |
|---|---|
| `logscan <map>` | That map's warnings from the raw server logs, sorted into fault types |
| `deps <map>` | Packages the map needs (and which are missing), classes loaded from the wrong package, foreign-engine data, embedded assets, LevelSummary |
| `inventory <map>` | Count of every object type in the map file |
| `export <map>` | Converts the map to editable text (`work\<Map>\<Map>.t3d`) and shows load warnings |
| `loadtest <map> [--fmj]` | Starts a short local server on the map and shows its warnings; `--fmj` adds the server's mutators |
| `audit <file.t3d>` | Level info, spawns, bot paths, items bots ignore, triggers, movers, teleporters |
| `fix-imports <in.unr> <out.unr>` | Fixes classes the map looks for in the wrong package (writes a new file) |
| `remap <in.t3d> <out.t3d>` | Swaps Unreal 1 items for their UT versions in a text export |
| `gen Class@x,y,z ...` | Text for new actors (PathNodes, PlayerStarts…) to paste into UnrealEd |

Run the tests with `python -m unittest`.

## Folders

| Folder | Contents |
|---|---|
| `maps/originals/` | Maps to work on. Put them here; they are never changed. |
| `work/<MapName>/` | Text exports, logs and audit output |
| `output/` | Finished maps, always under a new name |
| `reference/` | Background material and the server log analyses |

## Important: renamed maps

A repaired or edited map must be saved under a **new filename** before it goes on the server
(for example `DM-CyberSpace-FMJ.unr`). Players who already have the old file would otherwise get a
"version mismatch" error and could not join. This matters most for stock maps, which every player
already has. Add the new name to MapVote and remove the old one. The tools refuse to write a map
under its old name or the name of any map already installed.
