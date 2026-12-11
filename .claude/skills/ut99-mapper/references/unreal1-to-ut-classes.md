# Unreal 1 → UT class table

Source: `Botpack.DMMutator.CheckReplacement` (UT 469), exported with
`ucc batchexport Botpack.u class uc <dir>`. The same table is `ut99map.tables.UNREAL1_TO_UT`.
DeathMatchPlus applies it at match start using `IsA`, so subclasses are swapped too. A map that
still contains these classes works in UT: the swap happens at runtime. Replacing them in the
map (`remap`) is only needed when the classes fail to load or the author wants UT items placed
deliberately.

| Unreal 1 | UT (Botpack) |
|---|---|
| Stinger | PulseGun |
| Rifle | SniperRifle |
| Razorjack | Ripper |
| Minigun | Minigun2 |
| AutoMag | Enforcer |
| Eightball | UT_Eightball |
| FlakCannon | UT_FlakCannon |
| ASMD | ShockRifle |
| GESBioRifle | UT_BioRifle |
| DispersionPistol | ImpactHammer |
| ASMDAmmo | ShockCore |
| RocketCan | RocketPack |
| StingerAmmo | PAmmo |
| RazorAmmo | BladeHopper |
| RifleRound | RifleShell |
| RifleAmmo | BulletBox |
| FlakBox | FlakAmmo |
| Clip | EClip |
| ShellBox | MiniAmmo |
| Sludge | BioAmmo |
| JumpBoots | UT_JumpBoots (removed in JumpMatch) |
| Amplifier | UDamage |
| WeaponPowerUp | removed |
| KevlarSuit | ThighPads |
| SuperHealth | HealthPack |
| Armor | Armor2 |
| Bandages | HealthVial |
| Health (not HealthPack/HealthVial/MedBox/NaliFruit) | MedBox |
| ShieldBelt (incl. PowerShield) | UT_ShieldBelt |
| Invisibility | UT_Invisibility |

**Not replaced** (stay as Unreal items in a UT match): NaliFruit, ForceField, AsbestosSuit,
SCUBAGear, ToxinSuit, Translator, Flare, Flashlight, SearchLight, Seeds, VoiceBox, Dampener.

Note: names like RocketPack, BulletBox, ShockCore, HealthVial and BioAmmo are **UT** classes.
Always check a class's real package (`deps` / `inventory`), not its name.
