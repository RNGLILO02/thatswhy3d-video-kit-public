#!/usr/bin/env python3
"""Write 1530x2720 PNGs next to the shipped half-size JPEGs.

The cinematic render, and a pixel-matched depth pass, expect portrait PNGs
at 1530x2720 named as in examples/cinematic-stills/shots.json
(S01_quiet_suite.png and so on). This repository ships 765x1360 JPEGs, which
are exactly half of that frame. Lanczos upscale is a fallback so the pipeline
runs. It is not a reconstruction of the original stills. Replace the PNGs
with the full-resolution exports when you have them.

An existing PNG is kept, whatever its size or age. Pass --force to replace
it with a new Lanczos upscale of the JPEG.
"""
import argparse
import sys
from pathlib import Path

SETUP_MESSAGE = "Pillow is required. Run: bash scripts/setup.sh"
HANDOFF_FLAG = "KIT_UPSCALE_HANDOFF"

try:
    from PIL import Image
except ImportError:
    # `python3 scripts/upscale-stills.py` on a fresh machine uses the system
    # interpreter. Hand over to the kit virtualenv once. If Pillow is still
    # missing after that (a damaged .venv whose python is the system one),
    # stop with the setup message instead of re-executing forever.
    import os

    if os.environ.get(HANDOFF_FLAG) == "1":
        sys.exit(f"{SETUP_MESSAGE}\n(.venv/bin/python was tried and has no Pillow; the virtualenv may be damaged.)")
    venv_python = Path(
        os.environ.get("KIT_VENV_PYTHON")  # test hook
        or Path(__file__).resolve().parents[1] / ".venv" / "bin" / "python"
    )
    if venv_python.is_file() and os.access(venv_python, os.X_OK):
        os.environ[HANDOFF_FLAG] = "1"
        os.execv(str(venv_python), [str(venv_python), *sys.argv])
    sys.exit(SETUP_MESSAGE)

TARGET = (1530, 2720)
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STILLS = ROOT / "examples" / "cinematic-stills" / "stills"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Lanczos-upscale S*.jpg stills to 1530x2720 PNGs. "
            "An existing PNG is kept unless --force is set."
        )
    )
    parser.add_argument(
        "stills",
        nargs="?",
        type=Path,
        default=DEFAULT_STILLS,
        help="directory of S*.jpg stills (default: examples/cinematic-stills/stills)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing PNG with a Lanczos upscale of the JPEG",
    )
    return parser.parse_args(argv)


def keep_label(png):
    try:
        with Image.open(png) as existing:
            width, height = existing.size
    except OSError:
        return f"keep {png.name}"
    return f"keep {png.name} {width}x{height}"


def main(argv=None):
    args = parse_args(argv)
    stills = args.stills
    written = 0
    for jpg in sorted(stills.glob("S*.jpg")):
        png = jpg.with_suffix(".png")
        if png.is_file() and not args.force:
            print(keep_label(png))
            continue
        with Image.open(jpg) as im:
            rgb = im.convert("RGB")
            up = rgb.resize(TARGET, Image.Resampling.LANCZOS)
            up.save(png, format="PNG", optimize=True)
            written += 1
            print(
                f"upscaled {jpg.name} {rgb.size[0]}x{rgb.size[1]} -> "
                f"{png.name} {TARGET[0]}x{TARGET[1]}"
            )
    if written == 0 and not any(stills.glob("S*.png")):
        sys.exit(f"No S*.jpg stills in {stills}")
    print(f"Upscale fallback wrote {written} PNG(s) in {stills}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
