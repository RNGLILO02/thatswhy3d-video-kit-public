"""Scale inset stills into film/ and write a credits file.

Reference photographs are not shipped. Missing files become flat placeholder
plates and are named as such in the credits, with no photo license claimed.
A supplied photograph needs a <stem>.credit.json sidecar with its creator,
source URL and license (see scripts/photo_credits.py); the build stops
without one. AI reference stills are read from assets/flow/reference.

The credits text goes to $OUT_DIR/C_credits.txt (default <kit>/out, the same
setting render.sh uses) and qa/credits.txt; film/credits.json feeds the
on-screen credit block in build.py.
"""
from pathlib import Path
import json
import os
import subprocess as sp
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PHOTOS = ROOT / "assets" / "reference-photos"
FLOW = ROOT / "assets" / "flow" / "reference"
FILM = HERE / "film"
sys.path.insert(0, str(ROOT / "scripts"))
from photo_credits import credit_lines, load_credit  # noqa: E402
OUT = Path(os.environ.get("OUT_DIR") or ROOT / "out")
CREDITS_TABLE = PHOTOS / "CREDITS.md"

PHOTOS_USED = [
    "dental-chair.jpg",
    "elevators.jpg",
    "forceps.jpg",
    "sutures.jpg",
    "explorer.jpg",
    "high-speed-handpiece.jpg",
    "led-curing-light.png",
]
GENERATED = [
    "surgical-handpiece.png",
    "detector-dye.png",
    "etch-and-bond.png",
    "articulating-paper.png",
]

def find_asset(name, folder):
    stem = Path(name).stem
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        path = folder / f"{stem}{ext}"
        if path.is_file():
            return path
    return None

def subject_for(name):
    """Subject and shots from the reference table. Never a license."""
    stem = Path(name).stem
    if CREDITS_TABLE.is_file():
        for line in CREDITS_TABLE.read_text().splitlines():
            if f"`{name}`" in line or f"`{stem}." in line:
                cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
                if len(cells) > 3:
                    return cells[1], cells[3].split(",")[0].strip()
    return stem, name

def write_plate(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src is not None:
        sp.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-map_metadata", "-1",
             "-vf", "scale=840:560:flags=lanczos:force_original_aspect_ratio=decrease,pad=840:560:(ow-iw)/2:(oh-ih)/2:color=0x17323a",
             str(dest)],
            check=True,
        )
        return False
    sp.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=0x17323a:s=840x560",
         "-frames:v", "1", "-map_metadata", "-1", str(dest)],
        check=True,
    )
    return True

def copy_runtime():
    font = HERE / "node_modules" / "@fontsource-variable" / "manrope" / "files" / "manrope-latin-wght-normal.woff2"
    gsap = HERE / "node_modules" / "gsap" / "dist" / "gsap.min.js"
    if not gsap.is_file():
        raise SystemExit(
            f"GSAP is not installed ({gsap.relative_to(ROOT)} is missing).\n"
            "Run: bash scripts/setup.sh   (or: cd examples/treatment-motion && npm ci)"
        )
    (FILM / "gsap.min.js").write_bytes(gsap.read_bytes())
    if font.is_file():
        (FILM / "manrope.woff2").write_bytes(font.read_bytes())

# Closing card: 1080 px frame minus the 84 px side padding. Widths are
# estimated per character, conservatively for bold Manrope (measured ~0.51 em
# on mixed text; 0.62 em leaves room for wide capitals), so the result is the
# same on every machine. look.css also caps the card at this width.
CARD_WIDTH = 912
EM = 0.62
SIZES = {"title": 38, "line": 36, "small": 31}

def fits(text, key):
    return len(text) * EM * SIZES[key] <= CARD_WIDTH

def on_screen(supplied):
    """Three static lines for the closing card, from the assets actually used.
    Falls back to a compact credit when names or licenses would not fit; the
    full attribution is always in C_credits.txt."""
    small = "Full credits in C_credits.txt"
    if not supplied:
        return {"title": "Inset photos · placeholders",
                "line": "No photographs included",
                "small": "See C_credits.txt"}
    creators = sorted({c["creator"] for c in supplied})
    licenses = sorted({c["license"] for c in supplied})
    count = f"{len(creators)} credited source" + ("s" if len(creators) > 1 else "")
    title = f"Photos · {' · '.join(creators)}" if len(creators) <= 2 else f"Photos · {count}"
    if not fits(title, "title"):
        title = f"Photos · {count}"
    line = " · ".join(licenses)
    if not fits(line, "line"):
        line = f"{len(licenses)} licenses · see full credits" if len(licenses) > 1 else "License: see full credits"
    return {"title": title, "line": line, "small": small}

def main():
    FILM.mkdir(exist_ok=True)
    copy_runtime()
    plates = [(name, find_asset(name, PHOTOS)) for name in PHOTOS_USED]
    # Validate every supplied photo before writing anything.
    credits = {name: load_credit(src) for name, src in plates if src is not None}
    lines = [
        "Two dental treatments | C",
        "",
        "Reference photographs are not included in this kit.",
        "Missing plates are flat placeholders and carry no photo credit.",
        "Supplied photographs are credited from their .credit.json sidecar.",
        "Share-alike terms stay with any adapted CC BY-SA image.",
        "",
    ]
    for name, src in plates:
        write_plate(src, FILM / f"{Path(name).stem}.png")
        subject, shot = subject_for(name)
        if src is None:
            lines += [f"{shot} | {name}", f"    {subject}", "    placeholder, photograph not included", ""]
        else:
            lines += [f"{shot} | {src.name}", f"    {subject}", *credit_lines(credits[name]),
                      "    Adapted: scaled and letterboxed to 840x560", ""]
    lines.append("Illustrative, AI-generated stills (Nano Banana 3 in Google Flow) supplied with the project")
    for shot, name in zip(["C04", "C11", "C12", "C14"], GENERATED):
        src = find_asset(name, FLOW)
        missing = write_plate(src, FILM / f"{Path(name).stem}.png")
        lines.append(f"{shot} | {name}" + (" | placeholder, file missing" if missing else ""))
    text = "\n".join(lines) + "\n"
    (FILM / "credits.json").write_text(json.dumps(on_screen(list(credits.values())), ensure_ascii=False, indent=2) + "\n")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "C_credits.txt").write_text(text)
    (HERE / "qa").mkdir(exist_ok=True)
    (HERE / "qa" / "credits.txt").write_text(text)
    print(f"Wrote {OUT / 'C_credits.txt'}")

if __name__ == "__main__":
    main()
