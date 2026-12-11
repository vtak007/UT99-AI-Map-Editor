# UT99 AI Map Editor — Project Memory

Persistent notes for this project. Read at the start of every session.
See `CLAUDE.md` for project-specific details.

## CONFIRMED ROOT CAUSES

- **December 2026 map-fault taxonomy (from the 2026-12-01..09 log analyses).** Six classes:
  A missing dependency packages (DM-1on1-Sph3res-v2, DM-Codex, DM-CodexEvolved, DM-Agony,
  DM-1on1-DavidM); B legacy serialized data — `Property TextureMaterial of Class Engine.Texture
  not found` + `Skipping n bytes` (DM-TempleOfWindAndFire, DM-Temple0fTheWinds, DM-Codex);
  C broken mover bounding boxes (DM-CyberSpace, DM-FastPaced RotatingMover); D Unreal 1 class
  content (DM-Radikus); E maps that expose mod bugs (DM-Peak bbPlayer.Died, DM-Peaked/DM-Codex
  flak chunk spawns, DM-WalkingDead CreatureCarcass); F noise charged to whichever map was running
  (custom skin textures, NexgenPlayerLookup). Full catalogue: the skill's `error-catalog.md`.

## RULED-OUT THEORIES

- **"UnrealI is not shipped with UT99" (12-09 analysis, DM-Radikus) is wrong.**
  `C:\UnrealTournament\System\UnrealI.u` exists. The real cause of `Missing Class UnrealI.*` on
  DM-Radikus must be confirmed from the raw log before any fix.

## PROJECT CONVENTIONS

- Inputs in `maps/originals/` are read-only; outputs go to `work/` or `output/`.
- Modified maps get a new filename (version-mismatch rule, see `CLAUDE.md`).
- Map binaries, T3D exports and log analyses are gitignored.
- Docs (`README.md`, `CLAUDE.md`, this file, `open-items.md`, `Workspace Map.md`) are updated only
  after a change is tested and approved; that update precedes any merge to main.
- Point at code by symbol, never by line number.

## CHANGE LOG

- 2026-12-10 — Project created: git repo, folder layout, house docs; December analyses moved to `reference/log-analyses/2026-12/`; `DM-Escalate-v3.unr` moved to `maps/originals/`.
