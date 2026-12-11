---
name: ut99-mapper
description: Diagnose, repair, modify or complete UT99 (469) maps for the FMJ Deathmatch server using the ut99map Python toolkit and guided UnrealEd 2.2 steps. Use for any map error from the server logs (missing packages, "Missing Class", "TextureMaterial not found", "FixUpMoversBoundingBox", Accessed None on a specific map), for auditing a .unr/.t3d, for adding actors (PathNodes, PlayerStarts, items, lights), or for finishing an incomplete map.
---

# UT99 Mapper

Toolkit: `python -m ut99map <command>` from the project root (stdlib Python, no install).
The user is new to UnrealEd: every editor step you ask for must be numbered, exact, and say
what they should see. Reference files in `references/`:

| File | Use it for |
|---|---|
| `error-catalog.md` | Fault classes A–F, how each shows in the log, what is and is not a map fault |
| `unrealed-howto.md` | Click-by-click UnrealEd 2.2 procedures to hand to the user |
| `t3d-format.md` | T3D structure, what survives a T3D round trip, pasting actors |
| `unreal1-to-ut-classes.md` | DMMutator's Unreal 1 → UT class table |

## Ground rules (non-negotiable)

1. **Never modify an original.** Inputs live in `maps/originals/` (or the UT `Maps` folder);
   every command writes a new file. `safety.check_output` enforces this.
2. **A changed map gets a new filename** (`DM-Name-FMJ.unr`), never the old one — clients that
   have the old file get a version mismatch. Stock maps can never be fixed in place. Every
   output also needs a new GUID: UnrealEd's Save gives one; `fix-imports` writes one.
3. **Diagnose before repairing**, from the raw log and the file (`logscan`, `deps`, `audit`).
   The daily AI log analyses have been wrong about map faults (see `error-catalog.md`); treat
   them as leads only.
4. **Repairs and deployments only when the user asks.** Show the diagnosis and proposed fix
   first. Deploying to the server is the user's step.
5. **Verify every repair** with `export` (load warnings) and `loadtest` before handing it over,
   then the user plays it locally, then the next day's server log confirms.

## Commands

| Command | What it does |
|---|---|
| `logscan <map> [--pattern 'server.202612*.log'] [--with-deps]` | The map's warnings from the raw server logs, sorted into fault classes A–F; names broken movers |
| `deps <map>` | Packages (missing?), classes imported from the wrong package (D), foreign-engine properties in the map or its packages (B), Unreal 1 items, embedded assets |
| `inventory <map>` | Object class histogram straight from the .unr |
| `export <map>` | UCC exports the level to `work/<Map>/<Map>.t3d`; prints load warnings |
| `loadtest <map> [--seconds 25] [--fmj]` | Local dedicated server load; prints warnings after LoadMap, incl. mover checks that only a real load runs. `--fmj` adds the server's gameplay mutators (IG+, NoUDamage…) |
| `audit <t3d>` | LevelInfo, spawns, bot-route coverage, Event/Tag links, triggered movers, teleporters, Unreal 1 items, vertex drift |
| `fix-imports <src.unr> <dst.unr>` | Binary fix for class D: re-point class imports to the package that defines them; new GUID |
| `remap <src.t3d> <dst.t3d>` | Swap Unreal 1 inventory classes for UT ones in a T3D |
| `gen Class@x,y,z ... [--out f.t3d]` | T3D text for new actors, to paste into UnrealEd |

`<map>` may be a path or a bare name looked up in `maps/originals/`, `output/`, then
`C:\UnrealTournament\Maps`. Add `--json` for machine-readable output.

## Triage workflow (a map is reported broken)

1. `logscan <map>` — which classes appear, how often, which movers/classes/packages by name.
   Class F only → tell the user it is not a map fault and stop.
2. `deps <map>` — confirms A, B, D from the file itself.
3. `export <map>` then `audit work/<Map>/<Map>.t3d` — content and logic problems.
4. `loadtest <map>` — reproduces load-time warnings (C appears only here, not in `export`).
5. Report: class, evidence (quote the log line), root cause, proposed fix route, risk. Wait.

## Repair playbooks

- **A — missing map dependency** (`deps` shows MISSING). Get the package from the map's
  original download, install it in the matching UT folder and on the server/redirect. If it
  cannot be found, the map must be re-textured in UnrealEd (Save As new name).
  Before calling anything class A, run `logscan --with-deps`: in December 2026 every
  "Can't find file for package" was a player's skin/voice pack (class F).
- **B — foreign-engine data** (`Property TextureMaterial ... not found`). Check `deps` for
  *where* it lives. In the map → open in UnrealEd 469 and Save As a new name, then `export`
  and confirm the warnings are gone. In a dependency texture package (e.g. `Hell.utx`,
  `Wood.utx`) → it is not the map's fault; do not re-save shared/stock packages (every client
  has them). Options: accept as cosmetic, or re-texture the affected surfaces.
- **C — broken mover bounding box** (`FixUpMoversBoundingBox ... Mover N uses an outer
  bounding box`). 469 fixes it at every load, so it is cosmetic until proven otherwise. Repair
  candidates, in order, each verified with `loadtest` on the new file: (1) open and Save As in
  UnrealEd 469; (2) select the named mover(s), Copy, Delete, Paste, Build All, Save As;
  (3) rebuild the mover brush. Record which one worked in `MEMORY.md`.
- **D — missing or moved class** (`Missing2 Class Class UnrealI.X`). Check first whether the
  actors survive: compare `export` of the original with `audit` counts — in 469 they usually do
  and the warning is cosmetic. To silence it: `fix-imports` the .unr to `output/<Map>-FMJ.unr`
  (or Save As in 469 UnrealEd, which rewrites imports), then `export` and `loadtest`. If classes
  are defined nowhere, actors really are lost: `remap` in a T3D or replace in UnrealEd.
- **E — map content triggers code without a None check.** Reproduce with `loadtest --fmj`
  (server mutators), then find the trigger in the map. Known links: `ReplaceWith Accessed None
  'A'` = Unreal 1 items with no InventorySpot (`audit` "Items with no InventorySpot") → Build
  Paths fixes it; `NexgenLogFile ... 'Summary'` = no LevelSummary (`deps`) → a 469 UnrealEd
  save adds it *(unverified)*. Where no map feature is linked (e.g. bbPlayer.Died 'Weapon'),
  it is a mod bug: recommend reporting it, no map edit.

## Completion playbook (unfinished DM map)

1. `deps`, `export`, `audit`. Build a gap list: missing LevelInfo fields (Title, Author,
   IdealPlayerCount, Screenshot), PlayerStarts (aim for 12–16 on a 12-player server, none
   within 128 uu of another), bot routes (`uncovered` list, PathNodes), dead logic (Events with
   no Tag, `Trigger*` movers nothing fires), Unreal 1 items (decide keep/swap with the user).
2. Agree the scope with the user before generating anything.
3. Generate actors with `gen` into `work/<Map>/add-*.t3d`. PathNode rules: within ~700 uu of
   each other and of every item/spawn, with line of sight, about 48 uu above the floor, never
   inside geometry. Claude cannot see geometry: propose positions from existing actors
   (items, spawns, lights sit in open space) and let UnrealEd's path view confirm.
4. The user pastes them (`unrealed-howto.md` → "Paste generated actors"), then runs Build All
   and Build Paths, checks the path lines, and saves under the new name into `output/`.
5. Re-run `export` + `audit` on the saved map; iterate.

## Hand-over checklist for a finished map

- New filename, new GUID (`deps` prints it), saved in `output/`.
- `export`: no new load warnings. `loadtest`: clean. `audit`: no regressions.
- User played it locally (Practice Session) with bots.
- Deployment (user): `ucc compress output/<Map>.unr` for the redirect `.uz`, upload the
  `.unr` to the server `Maps` folder and the `.uz` to the redirect, add the new name to the
  MapVote list and remove the old one. Track it as a VERIFY item in `open-items.md`.
