"""Reference tables.

UNREAL1_TO_UT is taken verbatim from Botpack.DMMutator.CheckReplacement (UT 469): at match
start DeathMatchPlus swaps these Unreal 1 inventory classes (and their subclasses, via IsA) for
the Botpack class. None = the actor is removed. Exported from Botpack.u with
`ucc batchexport Botpack.u class uc <dir>`.
"""

UNREAL1_TO_UT = {
    # weapons
    "stinger": "PulseGun", "rifle": "SniperRifle", "razorjack": "Ripper",
    "minigun": "Minigun2", "automag": "Enforcer", "eightball": "UT_Eightball",
    "flakcannon": "UT_FlakCannon", "asmd": "ShockRifle", "gesbiorifle": "UT_BioRifle",
    "dispersionpistol": "ImpactHammer",
    # ammo
    "asmdammo": "ShockCore", "rocketcan": "RocketPack", "stingerammo": "PAmmo",
    "razorammo": "BladeHopper", "rifleround": "RifleShell", "rifleammo": "BulletBox",
    "flakbox": "FlakAmmo", "clip": "EClip", "shellbox": "MiniAmmo", "sludge": "BioAmmo",
    # pickups
    "jumpboots": "UT_JumpBoots", "amplifier": "UDamage", "weaponpowerup": None,
    "kevlarsuit": "ThighPads", "superhealth": "HealthPack", "armor": "Armor2",
    "bandages": "HealthVial", "health": "MedBox", "shieldbelt": "UT_ShieldBelt",
    "powershield": "UT_ShieldBelt",   # subclass of ShieldBelt
    "invisibility": "UT_Invisibility",
}

# Unreal 1 pickups DMMutator leaves alone: they stay in the match as Unreal items.
UNREAL1_KEPT = {
    "nalifruit", "forcefield", "asbestossuit", "scubagear", "toxinsuit", "translator",
    "flare", "flashlight", "searchlight", "seeds", "voicebox", "dampener",
}

NAV_CLASSES = {
    "pathnode", "playerstart", "inventoryspot", "liftcenter", "liftexit", "teleporter",
    "visibleteleporter", "jumpspot", "defensepoint", "ambushpoint", "buttonmarker",
    "translocdest", "translocstart", "alternatepath", "blockedpath", "warpzonemarker",
    "triggermarker", "spawnpoint", "homebase", "patrolpoint",
}

# Nav points that bots route along (InventorySpots are added by Build Paths at each item and
# are not counted as coverage).
ROUTE_CLASSES = NAV_CLASSES - {"inventoryspot"}

UT_INVENTORY = {
    "enforcer", "doubleenforcer", "impacthammer", "ut_biorifle", "shockrifle",
    "supershockrifle", "pulsegun", "ripper", "minigun2", "ut_flakcannon", "ut_eightball",
    "sniperrifle", "warheadlauncher", "translocator", "chainsaw",
    "eclip", "miniammo", "bioammo", "shockcore", "supershockcore", "pammo", "bladehopper",
    "flakammo", "rocketpack", "bulletbox", "rifleshell", "warheadammo",
    "healthvial", "medbox", "healthpack", "armor2", "thighpads", "ut_shieldbelt",
    "udamage", "ut_invisibility", "ut_jumpboots",
}

INVENTORY = UT_INVENTORY | set(UNREAL1_TO_UT) | UNREAL1_KEPT

# Packages that players' clients send (skins, models, voices). "Can't find file for package"
# for one of these is client noise charged to whichever map was running — not a map fault.
COSMETIC_HINTS = ("skin", "commando", "soldier", "sgirl", "boss", "voice", "model", "male",
                  "female", "face", "arny", "blood2")
