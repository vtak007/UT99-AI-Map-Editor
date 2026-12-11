# UT99 AI Map Editor — Open Items

## Status

| # | Item | Status |
|---|---|---|
| 1 | DM-Radikus repair walkthrough (Build Paths + 469 save) | Ready — next session |
| 2 | DM-CyberSpace mover repair | Waiting on your approval |
| 3 | Complete DM-Escalate-v3 | Open — after item 1 |
| 4 | Triage remaining December maps (DM-FastPaced, DM-TempleOfWindAndFire, DM-Peak) | Open |
| 5 | Unverified UnrealEd steps in the how-to | Open — confirm during items 1–3 |
| 6 | Which Hell.utx / Wood.utx textures carry TextureMaterial | Open — needs a property-level reader or UnrealEd check |
| 7 | Mod bugs exposed by maps (IG+ bbPlayer.Died, flak chunk spawns, CreatureCarcass) | Accepted |
| 8 | Server-wide noise (GetRules Skills, NaN traces, player skin packages, NexgenPlayerLookup) | Accepted |

## VERIFY

None.

## WATCH

None.

## DECIDE

2. DM-CyberSpace: repair the three Recognizer movers (Save As in 469 UnrealEd, else copy/delete/paste Mover6–8), or leave it — 469 auto-fixes them at every load.

## BLOCKED

1. DM-Radikus repair: open in UnrealEd, Save As `DM-Radikus-FMJ.unr`, Build All + Build Paths, save; verify with `deps`, `audit`, `loadtest --fmj`. Waiting on the next session.
3. DM-Escalate-v3 completion: bot paths (0 PathNodes, 53 items/spawns uncovered), 18 `TriggerOpenTimed` doors nothing triggers, `stairs2` event with no Tag, IdealPlayerCount, screenshot. Waiting on item 1 (proves the UnrealEd paste/build steps).
4. Triage DM-FastPaced (RotatingMover0), DM-TempleOfWindAndFire (not in the local install — needs the server's copy), DM-Peak. Waiting on a session.
5. UnrealEd how-to steps marked *(unverified)*: Search for Actors, Build Paths menu, Show Paths, paste coordinates, screenshot import, whether a 469 save adds a LevelSummary. Waiting on the first walkthrough.
6. Find which textures in Hell.utx / Wood.utx carry TextureMaterial and whether the server's copies match the local ones. Waiting on a decision to build a property reader.

## ACCEPTED

7. Errors in IG+/UnrealShare code that a map only exposes (DM-Peak bbPlayer.Died 'Weapon', DM-Peaked/DM-Codex flak chunks, DM-WalkingDead CreatureCarcass): report to the mod maintainers; no map edit.
8. Server-wide log noise is not a map fault and is classed F by `logscan`.

## Git Actions Outstanding

None.
