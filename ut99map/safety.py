"""Output-path guards: never touch originals, never reuse a map name clients already have."""
from pathlib import Path

from . import config


class UnsafeOutput(Exception):
    pass


def check_output(out_path, src_path=None):
    """Raise UnsafeOutput if writing `out_path` could damage an input or break clients.

    Rules:
      * never write into maps/originals/ or over the source file;
      * a .unr output must not share its name with the source map, or with any map already in
        the UT Maps folder (stock or installed): clients holding the old file would get a
        package version mismatch.
    """
    out = Path(out_path).resolve()
    if config.ORIGINALS_DIR.resolve() in out.parents:
        raise UnsafeOutput(f"refusing to write into {config.ORIGINALS_DIR}")
    if src_path is not None:
        src = Path(src_path).resolve()
        if out == src:
            raise UnsafeOutput("refusing to overwrite the input file")
        if out.suffix.lower() == ".unr" and out.stem.lower() == src.stem.lower():
            raise UnsafeOutput(
                f"output map must get a new name (not {src.stem}); e.g. {src.stem}-FMJ.unr")
    if out.suffix.lower() == ".unr":
        installed = config.UT_ROOT / "Maps" / out.name
        if installed.exists():
            raise UnsafeOutput(
                f"{out.name} already exists in the UT Maps folder; choose a new map name")
    out.parent.mkdir(parents=True, exist_ok=True)
    return out
