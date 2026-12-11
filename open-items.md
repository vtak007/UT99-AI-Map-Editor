# UT99 AI Map Editor — Open Items

## Status

| # | Item | Status |
|---|---|---|
| 1 | Build Python toolkit + `ut99-mapper` skill | Open — in progress on `feature/mapper-toolkit` |
| 2 | Can 469 `ucc batchexport` export a level to T3D | Open — spike during item 1 |
| 3 | DM-Radikus: real cause of `Missing Class UnrealI.*` | Open — needs raw log check |
| 4 | Pilot repairs: DM-Radikus, DM-CyberSpace, DM-FastPaced, DM-TempleOfWindAndFire, missing-package maps | Open — after item 1 |
| 5 | Complete DM-Escalate-v3 | Open — after item 1 |
| 6 | Map-exposed mod bugs (DM-Peak, DM-Peaked, DM-Codex, DM-WalkingDead) | Accepted — triage only |

## VERIFY

None.

## WATCH

None.

## DECIDE

None.

## BLOCKED

1. Build the Python toolkit (`deps`, `inventory`, `audit`, `logscan`, `remap`, `gen`) and the `ut99-mapper` skill.
2. Test whether 469 `ucc batchexport` exports a level to T3D without UnrealEd.
3. DM-Radikus: confirm from the raw server log why UnrealI classes report missing (UnrealI.u is installed).
4. Pilot repairs of the December problem maps, each saved under a new name and verified in the next day's log analysis.
5. Complete DM-Escalate-v3: bot paths (0 PathNodes), Unreal 1 → UT item swap, gameplay pass.

## ACCEPTED

6. Errors on DM-Peak, DM-Peaked, DM-Codex and DM-WalkingDead come from IG+/UnrealShare code; the maps only expose them. Triage only unless a map change is shown to avoid them.

## Git Actions Outstanding

7. Commit the toolkit and skill on `feature/mapper-toolkit`.
8. Merge `feature/mapper-toolkit` to `main` after testing and doc update.
