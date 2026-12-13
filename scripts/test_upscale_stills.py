#!/usr/bin/env python3
"""An existing PNG is kept unless --force replaces it; the no-Pillow handoff is bounded.

Creates a throwaway stills directory, so it does not touch the shipped JPEGs.
The kept PNG is smaller than 1530x2720 and older than its JPEG, which is the
case the upscaler used to overwrite.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "upscale-stills.py"
TARGET = (1530, 2720)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def size(path):
    with Image.open(path) as im:
        return im.size


def run(stills, *extra):
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(stills), *extra],
        check=False,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(proc.stdout + proc.stderr)
    return proc.stdout


def main():
    with tempfile.TemporaryDirectory(prefix="upscale-stills-") as tmp:
        stills = Path(tmp)
        kept_jpg = stills / "S01_keep.jpg"
        kept_png = stills / "S01_keep.png"
        missing_jpg = stills / "S02_missing.jpg"
        missing_png = stills / "S02_missing.png"

        Image.new("RGB", (4, 4), (10, 20, 30)).save(kept_jpg, "JPEG")
        Image.new("RGB", (8, 8), (200, 10, 40)).save(kept_png)
        Image.new("RGB", (4, 4), (1, 2, 3)).save(missing_jpg, "JPEG")
        now = time.time()
        os.utime(kept_jpg, (now, now))
        os.utime(kept_png, (now - 50, now - 50))

        before = digest(kept_png)
        first = run(stills)
        if "keep S01_keep.png 8x8" not in first:
            raise SystemExit(f"expected the existing PNG to be kept:\n{first}")
        if "upscaled S01_keep.jpg" in first:
            raise SystemExit(f"default run replaced an existing PNG:\n{first}")
        if digest(kept_png) != before or size(kept_png) != (8, 8):
            raise SystemExit("default run changed the existing PNG")
        if "upscaled S02_missing.jpg" not in first or size(missing_png) != TARGET:
            raise SystemExit(f"a missing PNG was not written:\n{first}")

        Image.new("RGB", (2, 2), (9, 9, 9)).save(missing_png)
        planted = digest(missing_png)
        forced = run(stills, "--force")
        if "upscaled S01_keep.jpg" not in forced:
            raise SystemExit(f"--force did not replace the existing PNG:\n{forced}")
        if digest(kept_png) == before or size(kept_png) != TARGET:
            raise SystemExit("--force left the existing PNG unchanged")
        if digest(missing_png) == planted or size(missing_png) != TARGET:
            raise SystemExit("--force did not replace the previously written PNG")

    print("Existing PNG kept by default and replaced with --force.")
    handoff()


def handoff():
    """Start without Pillow (python -S hides site-packages).

    1. With the intact kit virtualenv, the script hands over once and works.
    2. With a "virtualenv" whose python also lacks Pillow, it stops after one
       attempt with the setup message instead of re-executing forever.
    """
    base = shutil.which("python3") or sys.executable
    probe = subprocess.run([base, "-S", "-c", "import PIL"], capture_output=True)
    if probe.returncode == 0:
        print("SKIP handoff test: Pillow importable without site-packages")
        return
    venv = ROOT / ".venv" / "bin" / "python"
    env = {k: v for k, v in os.environ.items() if k not in ("KIT_UPSCALE_HANDOFF", "KIT_VENV_PYTHON")}
    with tempfile.TemporaryDirectory(prefix="upscale-handoff-") as tmp:
        stills = Path(tmp)
        Image.new("RGB", (4, 4), (5, 6, 7)).save(stills / "S01_a.jpg", "JPEG")
        if venv.is_file():
            ok = subprocess.run([base, "-S", str(SCRIPT), str(stills)], env=env,
                                capture_output=True, text=True, timeout=120)
            if ok.returncode != 0 or size(stills / "S01_a.png") != TARGET:
                raise SystemExit(f"handoff to .venv failed:\n{ok.stdout}{ok.stderr}")
            print("No-Pillow start handed over to .venv and wrote the PNG.")
        else:
            print("SKIP successful-handoff case: no .venv")
        broken = stills / "broken-python"
        broken.write_text(f'#!/bin/sh\nexec "{base}" -S "$@"\n')
        broken.chmod(0o755)
        (stills / "S01_a.png").unlink(missing_ok=True)
        try:
            bad = subprocess.run([base, "-S", str(SCRIPT), str(stills)],
                                 env={**env, "KIT_VENV_PYTHON": str(broken)},
                                 capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            raise SystemExit("broken virtualenv: the upscaler kept re-executing")
        if bad.returncode == 0 or "bash scripts/setup.sh" not in bad.stderr:
            raise SystemExit(f"broken virtualenv did not fail with the setup message:\n{bad.stdout}{bad.stderr}")
        if (stills / "S01_a.png").exists():
            raise SystemExit("broken virtualenv still wrote a PNG")
        print("Broken virtualenv: one handoff attempt, then the setup message.")


if __name__ == "__main__":
    main()
