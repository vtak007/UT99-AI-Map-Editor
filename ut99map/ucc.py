"""Headless UCC helpers: export a map to T3D, and load-test a map the way the server does."""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import config

_WARN = re.compile(r"^(Warning|ScriptWarning|Error|Critical):\s*(.*)$")


def _run(args, timeout, expect_timeout=False):
    try:
        return subprocess.run([str(config.UCC_EXE), *args], cwd=config.UT_SYSTEM,
                              capture_output=True, text=True, errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        if not expect_timeout:
            raise
        return None


def _log_path(name) -> Path:
    """A log path UCC can take as `log=`: UCC splits its command line on spaces, so the
    project folder ("Claude Projects") cannot be used; log to the temp folder and copy."""
    p = Path(tempfile.gettempdir()) / f"ut99map-{name}"
    if " " in str(p):
        p = config.UT_SYSTEM / f"ut99map-{name}"
    if p.exists():
        p.unlink()
    return p


def _keep_log(tmp_log: Path, dest: Path) -> Path:
    if not tmp_log.exists():
        raise RuntimeError(f"UCC wrote no log ({tmp_log}); results would be unreliable")
    shutil.copyfile(tmp_log, dest)
    tmp_log.unlink()
    return dest


def export_t3d(map_path, out_dir=None) -> tuple[Path, list[str]]:
    """Export a map's level to <work>/<Map>/<Map>.t3d. Returns (t3d path, load warnings).

    Load warnings (e.g. 'Missing2 Class Class UnrealI.Health') are the same ones the server
    prints when it loads the map's package."""
    map_path = Path(map_path).resolve()
    out_dir = Path(out_dir) if out_dir else config.work_dir_for(map_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / "_export"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    tmp_log = _log_path("export.log")
    _run(["batchexport", str(map_path), "Level", "t3d", str(tmp), f"log={tmp_log}"], timeout=300)
    log = _keep_log(tmp_log, out_dir / "export.log")
    exported = tmp / "MyLevel.t3d"
    if not exported.exists():
        raise RuntimeError(f"UCC export failed; see {log}")
    dest = out_dir / f"{map_path.stem}.t3d"
    exported.replace(dest)
    shutil.rmtree(tmp)
    return dest, warnings_in(log)


def loadtest(map_path, seconds=25, out_dir=None, mutators=None) -> tuple[Path, list[str]]:
    """Start a local dedicated server on the map for `seconds`, then stop it.

    Reproduces map-load checks that only run in a real level load (e.g. 469's
    FixUpMoversBoundingBox). Returns (log path, warnings printed from LoadMap on)."""
    map_path = Path(map_path).resolve()
    out_dir = Path(out_dir) if out_dir else config.work_dir_for(map_path)
    tmp_log = _log_path("loadtest.log")
    url = f"{map_path}?game=Botpack.DeathMatchPlus"
    if mutators:
        url += f"?mutator={mutators}"
    _run(["server", url, "-nohomedir", "-forcelogflush", f"log={tmp_log}"],
         timeout=seconds, expect_timeout=True)
    log = _keep_log(tmp_log, out_dir / "loadtest.log")
    return log, warnings_in(log, after="LoadMap:")


def warnings_in(log_path, after=None) -> list[str]:
    if not Path(log_path).exists():
        return []
    out, started = [], after is None
    with open(log_path, encoding="latin-1", errors="replace") as f:
        for line in f:
            if not started:
                started = after in line
                continue
            m = _WARN.match(line.strip())
            if m:
                out.append(f"{m.group(1)}: {m.group(2)}")
    return out
