"""Paths used by the toolkit. Override with environment variables if the install moves."""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
UT_ROOT = Path(os.environ.get("UT99_ROOT", r"C:\UnrealTournament"))
UT_SYSTEM = UT_ROOT / "System"
UCC_EXE = UT_SYSTEM / "UCC.exe"
RAW_LOG_DIR = Path(os.environ.get(
    "UT99_RAW_LOG_DIR", r"D:\Dropbox\Gaming\UTLogs\ServerLogs\Raw Server Logs"))

ORIGINALS_DIR = PROJECT_ROOT / "maps" / "originals"
WORK_DIR = PROJECT_ROOT / "work"
OUTPUT_DIR = PROJECT_ROOT / "output"

# The FMJ server's gameplay mutators (from its Browse line), for loadtest --fmj. Admin/stats
# mutators (MapVote, HiddenAdmin, SmartSB, MatchLogger) are left out: they need server config.
FMJ_MUTATORS = ("NoInvisibility.NoInvisibility,NoUDamage.NoUDamage,WhoPushedMe.WhoPushedMe,"
                "InstaGibPlus_next-netcode-6fb37fce.UTPure,"
                "InstaGibPlus_next-netcode-6fb37fce.ST_Mutator,"
                "InstaGibPlus_next-netcode-6fb37fce.IGPlus_HitFeedback")

# Where UT looks for each package type, by extension.
PACKAGE_DIRS = {
    ".u": "System", ".utx": "Textures", ".uax": "Sounds",
    ".umx": "Music", ".unr": "Maps",
}


def find_package_file(name: str):
    """Return the installed file for package `name`, or None. Case-insensitive."""
    low = name.lower()
    for ext, sub in PACKAGE_DIRS.items():
        d = UT_ROOT / sub
        if not d.is_dir():
            continue
        cand = d / f"{name}{ext}"
        if cand.exists():
            return cand
        for f in d.glob(f"*{ext}"):
            if f.stem.lower() == low:
                return f
    return None


def work_dir_for(map_path) -> Path:
    d = WORK_DIR / Path(map_path).stem
    d.mkdir(parents=True, exist_ok=True)
    return d
