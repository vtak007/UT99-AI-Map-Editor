"""Read-only map checks: package dependencies (from .unr) and level content (from .t3d)."""
import collections
import math
import re

from . import classindex, config, tables
from .t3d import T3D
from .unrpkg import read_package

# Engine/core packages every UT install has; not worth listing as dependencies to fetch.
BASE_PACKAGES = {"core", "engine", "fire", "editor", "ipdrv", "uweb", "uwindow", "umenu",
                 "botpack", "unrealshare", "unreali", "uboot"}

# Class names whose presence in a map's name table marks data written by another engine
# branch (e.g. Unreal 227); 469 skips it at load with "Property ... not found".
FOREIGN_PROPERTIES = {"TextureMaterial"}


def deps(map_path) -> dict:
    """Dependency report for a .unr: packages, missing ones, misplaced classes, embedded assets."""
    pkg = read_package(map_path)
    index = classindex.load()
    packages = []
    for name in pkg.top_level_packages():
        f = config.find_package_file(name)
        packages.append({"name": name, "file": str(f) if f else None,
                         "base": name.lower() in BASE_PACKAGES})
    misplaced = []   # class imported from a package that does not define it (fault class D)
    for top, cls, idx in pkg.imported_classes():
        f = config.find_package_file(top)
        if f is None or f.suffix.lower() != ".u":
            continue
        if not (classindex.package_defines(index, top, cls) or classindex.is_native(index, top, cls)):
            misplaced.append({"import": idx, "package": top, "class": cls,
                              "defined_in": index.get(cls.lower(), [])})
    unreal1 = sorted({cls for top, cls, _ in pkg.imported_classes()
                      if top.lower() in ("unreali", "unrealshare")
                      and (cls.lower() in tables.UNREAL1_TO_UT or cls.lower() in tables.UNREAL1_KEPT)},
                     key=str.lower)
    return {
        "map": pkg.path.name, "version": pkg.version, "licensee": pkg.licensee,
        "guid": pkg.guid, "packages": packages,
        "missing": [p["name"] for p in packages if p["file"] is None],
        "misplaced_classes": misplaced,
        "unreal1_inventory": unreal1,
        "foreign_properties": sorted(FOREIGN_PROPERTIES & set(pkg.names)),
        "foreign_in_dependencies": _foreign_in_deps(packages),
        "embedded": dict(pkg.embedded()),
        "has_level_summary": any(pkg.export_class(e)[1] == "LevelSummary" for e in pkg.exports),
    }


def _foreign_in_deps(packages) -> dict:
    """Dependency packages (non-base) whose name table carries foreign-engine properties."""
    out = {}
    for p in packages:
        if p["base"] or not p["file"]:
            continue
        try:
            names = set(read_package(p["file"]).names)
        except Exception:
            continue
        hit = sorted(FOREIGN_PROPERTIES & names)
        if hit:
            out[p["name"]] = hit
    return out


def inventory(map_path) -> list[tuple[str, str, int]]:
    """(package, class, count) for every object class in the map, most common first."""
    pkg = read_package(map_path)
    skip = {"Model", "Polys", "Level", "LevelSummary", "Palette", "TextBuffer"}
    hist = pkg.class_histogram()
    return sorted(((p, c, n) for (p, c), n in hist.items() if c not in skip),
                  key=lambda t: (-t[2], t[1].lower()))


def _dist(a, b):
    return math.dist(a, b)


def audit_t3d(t3d_path, gap=700.0) -> dict:
    """Content audit of an exported level. All findings are leads to check, not verdicts."""
    doc = T3D.load(t3d_path)
    actors = doc.actors()
    by_cls = collections.Counter(a.cls for a in actors)
    lower = lambda a: a.cls.lower()

    li = next((a for a in actors if a.cls == "LevelInfo"), None)
    level = {}
    if li:
        p = li.props()
        level = {k: p.get(k) for k in ("Title", "Author", "IdealPlayerCount", "LevelEnterText",
                                        "Screenshot", "Song")}
        level["paths_built"] = "NavigationPointList" in p

    # --- spawns ---
    starts = [a for a in actors if lower(a) == "playerstart"]
    close_starts = []
    for i, a in enumerate(starts):
        for b in starts[i + 1:]:
            d = _dist(a.vector(), b.vector())
            if d < 128:
                close_starts.append((a.name, b.name, round(d)))

    # --- bot routes: items and spawns with no route node nearby ---
    routes = [a for a in actors if lower(a) in tables.ROUTE_CLASSES]
    route_pts = [(a.name, a.vector()) for a in routes]
    items = [a for a in actors if lower(a) in tables.INVENTORY]
    # Items no InventorySpot points at (paths not rebuilt since they were placed): bots ignore
    # them, and with IG+ ST_Mutator an Unreal 1 item here logs ReplaceWith Accessed None 'A'.
    marked = set()
    for a in actors:
        if lower(a) == "inventoryspot" and a.get("markedItem"):
            m = re.search(r"\.(\w+)'", a.get("markedItem"))
            if m:
                marked.add(m.group(1).lower())
    unmarked = [(a.cls, a.name) for a in items if a.name.lower() not in marked] if marked else []
    uncovered = []
    for a in items + starts:
        loc = a.vector()
        near = min((_dist(loc, p) for n, p in route_pts if n != a.name), default=math.inf)
        if near > gap:
            uncovered.append((a.cls, a.name, None if near == math.inf else round(near)))

    # --- logic links ---
    tags = collections.defaultdict(list)
    for a in actors:
        t = a.get("Tag")
        if t and t.lower() != a.cls.lower():
            tags[t.lower()].append(a.name)
    # Event sources: Event, plus custom dispatchers' OutEvents(n) / OutEventEx(n) etc.
    events = [(a.name, a.cls, v) for a in actors for k, v in a.props().items()
              if "event" in k.lower() and v and v.lower() != "none"]
    broken_events = [(n, c, e) for n, c, e in events if e.lower() not in tags]
    event_targets = {e.lower() for _, _, e in events}
    movers = []
    for a in actors:
        if "mover" not in lower(a):
            continue
        p = a.props()
        st = p.get("InitialState", "")
        movers.append({"name": a.name, "class": a.cls, "tag": p.get("Tag"),
                       "state": st or "(default)", "keys": p.get("NumKeys", "2 (default)"),
                       "orphan_trigger": bool(st and "trig" in st.lower()
                                              and (p.get("Tag", "").lower() not in event_targets))})
    teleporters = []
    for a in actors:
        if lower(a) in ("teleporter", "visibleteleporter"):
            url = a.get("URL", "")
            if url and "/" not in url and "#" not in url and url.lower() not in tags:
                teleporters.append((a.name, url))

    # --- unreal 1 inventory ---
    unreal1 = collections.Counter(a.cls for a in actors if lower(a) in tables.UNREAL1_TO_UT)
    unreal1_kept = collections.Counter(a.cls for a in actors if lower(a) in tables.UNREAL1_KEPT)

    # --- brush vertex drift (report only; tiny fractions near an integer) ---
    drift = collections.Counter()
    for a in actors:
        if lower(a) != "brush" and "mover" not in lower(a):
            continue
        for poly in a.polygons():
            for v in poly:
                for c in v:
                    f = abs(c - round(c))
                    if 0.0001 < f < 0.01:
                        drift[a.name] += 1
                        break

    return {
        "actors": len(actors), "classes": by_cls.most_common(), "level": level,
        "player_starts": len(starts), "close_starts": close_starts,
        "route_nodes": len(routes), "pathnodes": by_cls.get("PathNode", 0),
        "items": len(items), "uncovered": uncovered, "unmarked_items": unmarked,
        "broken_events": broken_events, "movers": movers, "broken_teleporters": teleporters,
        "unreal1_replaced_at_runtime": dict(unreal1), "unreal1_kept": dict(unreal1_kept),
        "vertex_drift": dict(drift),
    }
