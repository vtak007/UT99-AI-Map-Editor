"""Pull one map's warnings from the raw FMJ server logs and sort them into fault classes.

Lines are attributed to the map named by the most recent 'Log: Browse: <map>.unr' line, which is
how the server announces each level load. Classes follow the error catalogue:
  A missing map dependency    B legacy serialized data     C broken mover bounding box
  D missing/moved class       E map exposes a mod bug      F noise (not a map fault)
"""
import collections
import re
from pathlib import Path

from . import config, tables

_BROWSE = re.compile(r"Browse:\s*(?:.*[\\/])?([^\\/?]+?)\.unr", re.I)
_WARN = re.compile(r"^(Warning|ScriptWarning|Error|Critical):\s*(.*)$")
_PKG = re.compile(r"Can't find file for package \"([^\"]+)\"")
_MOVER = re.compile(r"((?:Rotating|Elevator|Assert|Attach|Gradual|Loop|Mixed)?Mover) \S+?\.(\w+) uses")


def classify(msg: str, map_deps: set | None = None) -> str:
    m = _PKG.search(msg)
    if m:
        pkg = m.group(1).lower()
        if map_deps is not None:
            return "A" if pkg in map_deps else "F"
        return "F" if any(h in pkg for h in tables.COSMETIC_HINTS) else "A"
    if msg.startswith("Skipping ") or (msg.startswith("Property ") and " not found" in msg):
        return "B"
    if ("bounding box" in msg or "FixUpMovers" in msg or "Applied fix strategy" in msg
            or msg.startswith("(Min=") or "Such movers" in msg):
        return "C"
    if msg.startswith("Missing") and " Class " in msg:
        return "D"
    if "Failed to load" in msg and "Texture" in msg:
        return "F"
    if "MultiLineCheck try trace for NaN" in msg:
        return "F"   # server-wide (stock maps too): a mod traces with a NaN direction
    if "DeathMatchPlus.GetRules" in msg:
        return "F"   # server-wide (every map): server query reads Skills[] past its end
    if "Mutator.ReplaceWith" in msg:
        return "E"   # Unreal 1 item with no InventorySpot, replaced again by IG+ ST_Mutator
    if "NexgenLogFile.beginLog" in msg and "'Summary'" in msg:
        return "E"   # map has no LevelSummary (early Unreal map)
    if "Accessed None" in msg or "assign variable through None" in msg:
        return "F" if "Nexgen" in msg else "E"
    return "?"


def _normalise(msg: str) -> str:
    msg = re.sub(r"\d+\.\d+", "N", msg)
    msg = re.sub(r"(Connection|TcpipConnection)\d+", r"\1N", msg)
    return msg


def scan(map_name: str, log_dir=None, pattern="server.*.log", map_deps=None):
    """Return {'files': n, 'loads': n, 'lines': Counter[(class, msg)], 'movers': set}."""
    target = Path(map_name).stem.lower()
    log_dir = Path(log_dir) if log_dir else config.RAW_LOG_DIR
    lines = collections.Counter()
    movers, loads, files = set(), 0, 0
    for f in sorted(log_dir.glob(pattern)):
        files += 1
        current = None
        with open(f, encoding="latin-1", errors="replace") as fh:
            for raw in fh:
                b = _BROWSE.search(raw)
                if b:
                    current = b.group(1).lower()
                    if current == target:
                        loads += 1
                    continue
                if current != target:
                    continue
                m = _WARN.match(raw.strip())
                if not m:
                    continue
                msg = m.group(2)
                mv = _MOVER.search(msg)
                if mv:
                    movers.add(f"{mv.group(1)} {mv.group(2)}")
                lines[(classify(msg, map_deps), f"{m.group(1)}: {_normalise(msg)}")] += 1
    return {"files": files, "loads": loads, "lines": lines, "movers": movers}
