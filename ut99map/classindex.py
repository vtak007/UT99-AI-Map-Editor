"""Index of which installed .u package defines which class (built from System/*.u, cached)."""
import json

from . import config
from .unrpkg import read_package

CACHE = config.WORK_DIR / ".classindex.json"


def _signature():
    return {f.name: f.stat().st_mtime for f in sorted(config.UT_SYSTEM.glob("*.u"))}


def load() -> dict[str, list[str]]:
    """Return {class name lower: [package, ...]}."""
    sig = _signature()
    if CACHE.exists():
        cached = json.loads(CACHE.read_text(encoding="utf-8"))
        if cached.get("sig") == sig:
            return cached["index"]
    index: dict[str, list[str]] = {}
    for f in sorted(config.UT_SYSTEM.glob("*.u")):
        try:
            pkg = read_package(f)
        except Exception:
            continue
        for e in pkg.exports:
            if e.class_ref == 0 and e.package_ref == 0:
                index.setdefault(e.object_name.lower(), []).append(f.stem)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps({"sig": sig, "index": index}), encoding="utf-8")
    return index


def package_defines(index, package: str, cls: str) -> bool:
    return package.lower() in (p.lower() for p in index.get(cls.lower(), []))


# Classes implemented only in C++ (no UClass export in any .u), always found at runtime.
NATIVE_PACKAGES = {"core", "engine"}


def is_native(index, package: str, cls: str) -> bool:
    return package.lower() in NATIVE_PACKAGES and cls.lower() not in index
