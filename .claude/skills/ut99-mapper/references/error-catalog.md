# Map fault catalogue (FMJ server, 469f)

Built from the raw server logs of 2026-12-01..10 (`D:\Dropbox\Gaming\UTLogs\ServerLogs\Raw
Server Logs`) and checked against the map files. Each class matches `logscan`'s labels.

| Class | Log signature | Map fault? | Tool that confirms |
|---|---|---|---|
| A | `Failed to load "X": Can't find file for package "X"` where X is a package the **map** imports | Yes | `deps` (MISSING), `logscan --with-deps` |
| B | `Property TextureMaterial of Class Engine.Texture not found` + `Skipping n bytes of type n` | Depends where the data lives | `deps` (foreign properties in map / dependencies) |
| C | `FixUpMoversBoundingBox check detected broken movers` / `Mover <Map>.MoverN uses an outer bounding box of` / `Applied fix strategy` | Yes (auto-fixed at load by 469) | `logscan` (mover names), `loadtest` |
| D | `Missing2 Class Class UnrealI.X` | Cosmetic in 469 (it finds the class elsewhere) | `deps` (misplaced classes), `export` |
| E | `Accessed None` / `Attempt to assign variable through None` in mod or engine code, concentrated on one map; `Mutator.ReplaceWith ... Accessed None 'A'`; `NexgenLogFile.beginLog ... 'Summary'` | Map content triggers code without a None check | `logscan`, `audit` (unmarked items), `deps` (LevelSummary), `loadtest --fmj` |
| F | Player skin/voice/model packages, `CommandoSkins.*` textures, `NexgenPlayerLookup ... Receiver`, `DeathMatchPlus.GetRules ... 'Skills' out of bounds` | No — charged to whichever map was running | `logscan` |

## What December actually showed

- **A did not occur.** Every "Can't find file for package" was a player cosmetic package:
  BelyjVoicePack, Blood2, BossSkins_BlackXan, CommandoSkins_chem, Commando_arny,
  Commandoskins_NeoCop, FCommandoStealthJen, FCommando_UKbots2, FCommandoskins_DarkWoman,
  Fcommandoskins_policegirl, JohnnyBravoVoice, OldModels, onyxvoice. The analyses blamed
  DM-1on1-Sph3res-v2, DM-Codex, DM-CodexEvolved, DM-Agony and DM-1on1-DavidM for these.
- **B**: DM-TempleOfWindAndFire / DM-TempleOfWind&Fire / DM-Temple0fTheWinds (hundreds per
  load), DM-AncientPhobos (6), DM-DarkFortress (1). For DM-Temple0fTheWinds and
  DM-AncientPhobos the property is in the **texture packages** `Hell.utx` and `Wood.utx`, not
  in the map. Those packages' GUIDs follow Epic's original pattern, so they look stock.
  Unconfirmed: which textures carry it, and whether the server's copies match.
- **C**: DM-CyberSpace Mover6, Mover7, Mover8 (total box reaches X=32768: one stray point);
  DM-FastPaced RotatingMover0. Fix strategy "2 (pre-469e)" is applied at every load.
- **D + E on DM-Radikus** (triaged 2026-12-11). An early Unreal package (v61); UnrealI.u *is*
  installed, so the 12-09 analysis's "UnrealI not shipped" is wrong. Three separate things:
  1. `Missing2 Class Class UnrealI.X` ×19: the map imports Health, ASMD, Stinger, ShieldBelt,
     Armor, WaterZone, LavaZone … from `UnrealI`; in 469 they live in `UnrealShare`. 469 still
     finds them — the T3D export of the original and of a `fix-imports` copy are identical, so
     **no actor is lost**. Cosmetic. `fix-imports` silences it.
  2. `DMMutator ... Mutator.ReplaceWith:01B2 Accessed None 'A'` ×5: Eightball0, Eightball2,
     FlakCannon1, FlakCannon2, Health6. Reproduced with `loadtest --fmj`; absent without IG+
     `ST_Mutator`. Cause: these items have no InventorySpot (17 items were placed after the
     last Build Paths). DMMutator swaps them for UT items; ST_Mutator immediately swaps those
     for its `ST_` items, so DMMutator's spawn returns None, and `Engine.Mutator.ReplaceWith`
     only checks for None on the InventorySpot branch. The ST_ items still appear; bots ignore
     all 17 unmarked items. Not affected by `fix-imports`.
  3. `NexgenLogFile.beginLog Accessed None 'Summary'`: the map has no LevelSummary object.
- **E**: `bbPlayer.Died Accessed None 'Weapon'` (IG+ next-netcode 6fb37fce) on many maps,
  most on DM-Peak; `ST_UT_FlakCannon.SpawnServerChunksAt/SlugAt` on DM-Peaked/DM-Codex;
  `CreatureCarcass.Dead.BaseChange 'DeathZone'` on DM-WalkingDead.
- Also seen on every map: `Botpack.DeathMatchPlus.GetRules Accessed array 'Skills' out of
  bounds (8/8)` — server-wide, class F.

## Old-format warnings that are harmless

`Property PlayerName of Class Engine.Camera not found` / `Skipping 7 bytes of type 7` on early
Unreal maps (seen on DM-Radikus): Camera data written by an old engine; dropped at load.
