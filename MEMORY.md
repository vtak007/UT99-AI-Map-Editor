# UT99 AI Map Editor — Project Memory

Persistent notes for this project. Read at the start of every session.
See `CLAUDE.md` for project-specific details. The full fault catalogue lives in the skill's
`references/error-catalog.md`.

## CONFIRMED ROOT CAUSES

- **"Can't find file for package" in December 2026 was never a map fault.** Every package named
  in the raw logs was a player's skin, voice or model pack (BossSkins_BlackXan, FCommando_UKbots2,
  onyxvoice, OldModels, …). The analyses blamed DM-1on1-Sph3res-v2, DM-Codex, DM-CodexEvolved,
  DM-Agony and DM-1on1-DavidM for whichever map was running.
- **DM-CyberSpace movers (confirmed 2026-12-11).** Mover6, Mover7, Mover8 (the "Recognizer"
  ships, 663 polys each) have one stray point at X=32768 in their compiled brush model; their
  polygons are correct. 469 applies "fix strategy 2" on every load. Reproduced with `loadtest`.
- **DM-Radikus (confirmed 2026-12-11), three separate issues, none loses actors:**
  1. `Missing2 Class Class UnrealI.X` ×19: v61 Unreal map imports classes from UnrealI that live
     in UnrealShare in 469. 469 still resolves them (T3D exports before/after `fix-imports` are
     identical). Cosmetic.
  2. `Mutator.ReplaceWith Accessed None 'A'` ×5 (Eightball0/2, FlakCannon1/2, Health6): 17 items
     have no InventorySpot; DMMutator's Unreal1→UT swap is itself replaced by IG+ ST_Mutator, so
     the spawn returns None, and Engine `Mutator.ReplaceWith` only None-checks the MyMarker
     branch. Reproduced with `loadtest --fmj`; absent without ST_Mutator. Bots ignore the 17.
  3. `NexgenLogFile.beginLog Accessed None 'Summary'`: the map has no LevelSummary.
- **TextureMaterial warnings (DM-Temple0fTheWinds, DM-AncientPhobos)** come from the texture
  packages `Hell.utx` and `Wood.utx`, not from the maps (`deps` "in dependency packages").
- **Server-wide noise:** `DeathMatchPlus.GetRules Accessed array 'Skills' out of bounds` and
  `ULevel::MultiLineCheck try trace for NaN vector` appear on stock maps too.
- **UCC `log=` breaks on paths with spaces** (confirmed 2026-12-11): no log is written, so
  `export`/`loadtest` reported 0 warnings. Fixed in `ucc._log_path`.

## RULED-OUT THEORIES

- **"UnrealI is not shipped with UT99" (12-09 analysis)** — wrong; `System\UnrealI.u` exists.
- **"DM-Radikus actors are lost because their classes are missing"** — wrong (see above).
- **"DM-TempleOfWindAndFire was saved by a newer/227 engine, re-save the map"** — not supported
  for DM-Temple0fTheWinds/DM-AncientPhobos: the property sits in Hell.utx/Wood.utx, whose GUIDs
  follow Epic's original pattern. Re-saving the map would not remove it. (DM-TempleOfWindAndFire
  itself is not in the local install; unchecked.)
- **Names like RocketPack, BulletBox, ShockCore, HealthVial, BioAmmo are Unreal 1 classes** —
  wrong; they are Botpack classes. Check a class's package with `deps`/`inventory`.

## PROJECT CONVENTIONS

- Inputs in `maps/originals/` are read-only; outputs go to `work/` or `output/`.
- Modified maps get a new filename and a new GUID (version-mismatch rule, see `CLAUDE.md`).
- Map binaries, T3D exports and log analyses are gitignored.
- Raw server logs mark each map load with `Log: Browse: <map>.unr?…`; `logscan` attributes lines
  to the last Browse.
- `ucc batchexport <map> Level t3d <dir>` exports a level headlessly; `ucc server <map>
  -forcelogflush log=<path>` reproduces load-time checks (mover bounding boxes run only there).
- Docs (`README.md`, `CLAUDE.md`, this file, `open-items.md`, `Workspace Map.md`) are updated only
  after a change is tested and approved; that update precedes any merge to main.
- Point at code by symbol, never by line number.

## CHANGE LOG

- 2026-12-11 — Created public GitHub repo vtak007/UT99-AI-Map-Editor and pushed main.
- 2026-12-11 — Merged `feature/mapper-toolkit` to main; docs updated.
- 2026-12-11 — Radikus triage: `audit` flags items with no InventorySpot, `deps` reports LevelSummary, `loadtest --fmj` runs the server's mutators; catalogue corrected.
- 2026-12-11 — CyberSpace triage: fixed UCC logging under paths with spaces; `audit` reads custom event sources (OutEventEx); NaN traces classed as noise.
- 2026-12-10 — Added the `ut99map` toolkit (package reader, T3D parser, audit, UCC export/loadtest, logscan, fix-imports, remap, gen) and the `ut99-mapper` skill.
- 2026-12-10 — Project created: git repo, folder layout, house docs; December analyses moved to `reference/log-analyses/2026-12/`; `DM-Escalate-v3.unr` moved to `maps/originals/`.
