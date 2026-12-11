"""python -m ut99map <command> ...  — see README / the ut99-mapper skill for the workflow."""
import argparse
import json
import sys
from pathlib import Path

from . import audit, config, edits, logscan, ucc

CLASS_NAMES = {"A": "missing map dependency", "B": "legacy/foreign serialized data",
               "C": "broken mover bounding box", "D": "missing or moved class",
               "E": "map exposes a mod bug", "F": "noise, not a map fault", "?": "unclassified"}


def _resolve_map(arg) -> Path:
    p = Path(arg)
    if p.exists():
        return p
    for d in (config.ORIGINALS_DIR, config.OUTPUT_DIR, config.UT_ROOT / "Maps"):
        for cand in (d / p.name, d / f"{p.name}.unr"):
            if cand.exists():
                return cand
    sys.exit(f"map not found: {arg}")


def _print(obj, as_json):
    if as_json:
        print(json.dumps(obj, indent=2, default=str))
        return True
    return False


def cmd_deps(a):
    r = audit.deps(_resolve_map(a.map))
    if _print(r, a.json):
        return
    print(f"{r['map']}  package v{r['version']} licensee {r['licensee']}  GUID {r['guid']}")
    print("Packages:")
    for p in r["packages"]:
        state = "base" if p["base"] else ("ok  " if p["file"] else "MISSING")
        print(f"  [{state}] {p['name']}" + (f"  ({p['file']})" if p["file"] and not p["base"] else ""))
    print(f"Missing packages (A): {r['missing'] or 'none'}")
    print("Classes imported from a package that does not define them (D):")
    for m in r["misplaced_classes"] or []:
        print(f"  {m['package']}.{m['class']}  -> defined in {m['defined_in'] or 'NOTHING installed'}")
    if not r["misplaced_classes"]:
        print("  none")
    print(f"Foreign-engine properties in name table (B): {r['foreign_properties'] or 'none'}")
    print(f"  ...in dependency packages: {r['foreign_in_dependencies'] or 'none'}")
    print(f"Unreal 1 inventory classes used: {r['unreal1_inventory'] or 'none'}")
    print(f"Embedded assets (lost by a full T3D rebuild): {r['embedded'] or 'none'}")
    print(f"LevelSummary present: {'yes' if r['has_level_summary'] else 'NO (early Unreal map; Nexgen logs Accessed None Summary; a 469 UnrealEd save adds it)'}")


def cmd_inventory(a):
    rows = audit.inventory(_resolve_map(a.map))
    if _print(rows, a.json):
        return
    for p, c, n in rows:
        print(f"{n:5d}  {p}.{c}")


def cmd_export(a):
    path, warns = ucc.export_t3d(_resolve_map(a.map), a.out)
    print(f"T3D: {path}")
    print(f"Load warnings ({len(warns)}):")
    for w in warns:
        print(f"  {w}")


def cmd_loadtest(a):
    log, warns = ucc.loadtest(_resolve_map(a.map), a.seconds,
                              mutators=config.FMJ_MUTATORS if a.fmj else None)
    if _print({"log": str(log), "warnings": warns}, a.json):
        return
    print(f"Log: {log}")
    print(f"Warnings after LoadMap ({len(warns)}):")
    for w in warns:
        print(f"  [{logscan.classify(w.split(': ', 1)[-1])}] {w}")


def cmd_logscan(a):
    deps_set = None
    if a.with_deps:
        r = audit.deps(_resolve_map(a.map))
        deps_set = {p["name"].lower() for p in r["packages"]}
    r = logscan.scan(a.map, a.logs, a.pattern, deps_set)
    if _print({**r, "lines": [[c, m, n] for (c, m), n in r["lines"].most_common()]}, a.json):
        return
    print(f"{Path(a.map).stem}: {r['loads']} load(s) in {r['files']} log file(s)")
    if r["movers"]:
        print(f"Movers named by the server: {', '.join(sorted(r['movers']))}")
    by_class = {}
    for (c, m), n in r["lines"].items():
        by_class.setdefault(c, []).append((n, m))
    for c in sorted(by_class):
        rows = sorted(by_class[c], reverse=True)
        print(f"\n[{c}] {CLASS_NAMES[c]}  ({sum(n for n, _ in rows)} lines)")
        for n, m in rows[:a.top]:
            print(f"  {n:5d}  {m[:170]}")


def cmd_audit(a):
    r = audit.audit_t3d(a.t3d, a.gap)
    if _print(r, a.json):
        return
    lv = r["level"]
    print(f"Actors: {r['actors']}")
    print(f"LevelInfo: Title={lv.get('Title')!r} Author={lv.get('Author')!r} "
          f"IdealPlayerCount={lv.get('IdealPlayerCount')!r} Screenshot={'yes' if lv.get('Screenshot') else 'NO'} "
          f"PathsBuilt={'yes' if lv.get('paths_built') else 'NO'}")
    print(f"PlayerStarts: {r['player_starts']}   too close (<128uu): {r['close_starts'] or 'none'}")
    print(f"Route nodes: {r['route_nodes']} (PathNodes {r['pathnodes']})   items: {r['items']}")
    print(f"Items/spawns with no route node within {a.gap:.0f}uu: {len(r['uncovered'])}")
    for c, n, d in r["uncovered"][:a.top]:
        print(f"  {n} ({c}) nearest {d if d is not None else '-'}")
    um = r["unmarked_items"]
    print(f"Items with no InventorySpot (placed after the last Build Paths; bots ignore them): {len(um)}")
    if um:
        print("  " + ", ".join(n for _, n in um))
    print(f"Events with no matching Tag: {r['broken_events'] or 'none'}")
    print(f"Teleporter URLs with no matching Tag: {r['broken_teleporters'] or 'none'}")
    print(f"Movers: {len(r['movers'])}")
    for m in r["movers"]:
        flag = "  <- Trigger* state but no actor has Event=its Tag" if m["orphan_trigger"] else ""
        print(f"  {m['name']} ({m['class']}) Tag={m['tag']} State={m['state']} Keys={m['keys']}{flag}")
    print(f"Unreal 1 items (DMMutator swaps them at match start): {r['unreal1_replaced_at_runtime'] or 'none'}")
    print(f"Unreal 1 items kept as-is in UT: {r['unreal1_kept'] or 'none'}")
    print(f"Brushes with vertex drift (report only): {r['vertex_drift'] or 'none'}")


def cmd_remap(a):
    print(json.dumps(edits.remap_t3d(a.src, a.dst), indent=2))


def cmd_fix_imports(a):
    print(json.dumps(edits.fix_class_imports(_resolve_map(a.src), a.dst), indent=2))


def cmd_gen(a):
    specs = []
    for s in a.actor:
        cls, xyz = s.split("@", 1)
        x, y, z = (float(v) for v in xyz.split(","))
        specs.append((cls, (x, y, z), {}))
    text = edits.gen_actors(specs, a.start_index)
    if a.out:
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="latin-1", newline="")
        print(f"Wrote {out}")
    else:
        print(text)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ut99map", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_):
        p = sub.add_parser(name, help=help_)
        p.set_defaults(fn=fn)
        p.add_argument("--json", action="store_true")
        return p

    p = add("deps", cmd_deps, "package dependencies, misplaced classes, embedded assets (.unr)")
    p.add_argument("map")
    p = add("inventory", cmd_inventory, "object class histogram (.unr)")
    p.add_argument("map")
    p = add("export", cmd_export, "export the level to work/<Map>/<Map>.t3d via UCC")
    p.add_argument("map")
    p.add_argument("--out")
    p = add("loadtest", cmd_loadtest, "load the map in a local dedicated server, report warnings")
    p.add_argument("map")
    p.add_argument("--seconds", type=int, default=25)
    p.add_argument("--fmj", action="store_true", help="run with the FMJ server's gameplay mutators")
    p = add("logscan", cmd_logscan, "this map's warnings from the raw server logs, by fault class")
    p.add_argument("map")
    p.add_argument("--logs")
    p.add_argument("--pattern", default="server.*.log")
    p.add_argument("--with-deps", action="store_true",
                   help="classify missing packages using the map's own imports (needs the .unr)")
    p.add_argument("--top", type=int, default=15)
    p = add("audit", cmd_audit, "content audit of a T3D export")
    p.add_argument("t3d")
    p.add_argument("--gap", type=float, default=700.0)
    p.add_argument("--top", type=int, default=25)
    p = add("remap", cmd_remap, "swap Unreal 1 inventory for UT classes in a T3D (new file)")
    p.add_argument("src")
    p.add_argument("dst")
    p = add("fix-imports", cmd_fix_imports, "re-point misplaced class imports in a .unr (new file)")
    p.add_argument("src")
    p.add_argument("dst")
    p = add("gen", cmd_gen, "T3D text for new actors, e.g. PathNode@100,200,48")
    p.add_argument("actor", nargs="+")
    p.add_argument("--out")
    p.add_argument("--start-index", type=int, default=900)

    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
