"""Map edit operations. Every operation reads an input and writes a NEW file (see safety.py)."""
from pathlib import Path

from . import classindex, safety, tables
from .t3d import T3D, actor_block_text
from .unrpkg import package_import_ref, patch_class_imports, read_package

# Properties kept when an actor's class is swapped; everything else was a non-default value of
# the old class and may not exist (or mean the same) on the new one, so it is dropped and listed.
GENERIC_PROPS = {"Location", "Rotation", "Tag", "Event", "Group", "Level", "Region", "Name",
                 "bHidden", "RespawnTime", "bRotatingPickup", "MyMarker", "OldLocation",
                 "bDirectional", "DrawScale"}


def remap_t3d(src, dst, table=None, remove_dropped=True) -> dict:
    """Swap Unreal 1 inventory classes for their Botpack equivalents in a T3D file.

    Default table = UNREAL1_TO_UT (what DMMutator does at runtime). Entries mapped to None
    (e.g. WeaponPowerUp) are removed when remove_dropped is True."""
    dst = safety.check_output(dst, src)
    table = {k.lower(): v for k, v in (table or tables.UNREAL1_TO_UT).items()}
    doc = T3D.load(src)
    changed, removed, dropped_props = [], [], {}
    for a in list(doc.actors()):
        key = a.cls.lower()
        if key not in table:
            continue
        new = table[key]
        if new is None:
            if remove_dropped:
                doc.remove_actor(a)
                removed.append(a.name)
            continue
        old = a.cls
        a.set_class(new)
        if (a.get("Tag") or "").lower() == old.lower():
            a.set_prop("Tag", f'"{new}"')
        lost = a.drop_props(GENERIC_PROPS)
        if lost:
            dropped_props[a.name] = lost
        changed.append((a.name, old, new))
    doc.save(dst)
    return {"output": str(dst), "changed": changed, "removed": removed,
            "dropped_props": dropped_props}


def fix_class_imports(src, dst) -> dict:
    """Binary fix for fault class D: re-point class imports to the package that defines them.

    Example: an early Unreal map (package v61) imports `UnrealI.Health`, but in UT 469 Health
    lives in UnrealShare, so the server logs 'Missing2 Class Class UnrealI.Health' (469 still
    finds the class, so this mainly silences the warning). A class is moved only when exactly one installed package defines it; the
    package import is added if the map lacks it. Engine-native classes are skipped. Writes a
    new GUID."""
    dst = safety.check_output(dst, src)
    pkg = read_package(src)
    index = classindex.load()
    moves, moved, unresolved = {}, [], []
    for top, cls, idx in pkg.imported_classes():
        if classindex.package_defines(index, top, cls) or classindex.is_native(index, top, cls):
            continue
        homes = index.get(cls.lower(), [])
        if len(homes) == 1 and pkg.imports[idx].package_ref == package_import_ref(pkg, top):
            moves[idx] = homes[0]
            moved.append((cls, top, homes[0]))
        else:
            unresolved.append({"class": cls, "package": top, "defined_in": homes})
    if not moves:
        return {"output": None, "moved": [], "unresolved": unresolved}
    guid = patch_class_imports(src, dst, moves)
    return {"output": str(dst), "guid": guid, "moved": moved, "unresolved": unresolved}


def gen_actors(specs, start_index=900) -> str:
    """T3D text for new actors, ready to paste into UnrealEd (Edit > Paste) or append to a T3D.

    specs: iterable of (class, (x, y, z), {prop: raw value}). Names get a high index so they do
    not collide with existing actors (UnrealEd renames on paste if they do)."""
    out = ["Begin Map\r\n"]
    for n, (cls, loc, props) in enumerate(specs):
        out.append(actor_block_text(cls, f"{cls}{start_index + n}", loc, props))
    out.append("End Map\r\n")
    return "".join(out)


def append_actors(src, dst, text) -> dict:
    """Append generated actor blocks to a copy of a T3D file."""
    dst = safety.check_output(dst, src)
    doc = T3D.load(src)
    before = len(doc.actors())
    doc.add_actor_text(text)
    doc.save(dst)
    return {"output": str(dst), "added": len(doc.actors()) - before}
