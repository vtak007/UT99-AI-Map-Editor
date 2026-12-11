# UT99 AI Map Editor

Tools and a Claude Code skill for working on Unreal Tournament (UT99, 469f) maps with Claude:

- **Diagnose** map errors reported in the FMJ server logs (missing packages, legacy data,
  broken movers, Unreal 1 content).
- **Repair** them, mostly through T3D text exports that Claude reads and edits, plus guided
  UnrealEd 2 steps.
- **Modify and complete** maps, starting with the unfinished `DM-Escalate-v3`.

> Status: project scaffold. The Python toolkit and the `ut99-mapper` skill are being built on
> the `feature/mapper-toolkit` branch.

## Requirements

- Python 3.13 (standard library only)
- UT99 with the OldUnreal 469 patch and UnrealEd 2.2 at `C:\UnrealTournament`
- Claude Code, started in this folder

## Folders

| Folder | Contents |
|---|---|
| `maps/originals/` | Maps to work on. Put them here; they are never changed. |
| `work/<MapName>/` | T3D exports and audit reports |
| `output/` | Finished maps, always under a new name |
| `reference/` | Background material and the server log analyses |

## Important: renamed maps

A repaired or edited map must be saved under a **new filename** before it goes on the server
(for example `DM-CyberSpace-FMJ.unr`). Players who already have the old file would otherwise get a
"version mismatch" error and could not join. This matters most for stock maps, which every player
already has. Add the new name to MapVote and remove the old one.
