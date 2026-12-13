# Stills

The cinematic render and a pixel-matched depth pass expect one portrait PNG per shot at **1530×2720**, named as in `shots.json` (`S01_quiet_suite.png` through `S12_etch_and_bond.png`).

This directory ships **765×1360 JPEGs**, half of that frame, so the repository stays small. They are the generated stills, re-encoded without metadata.

```bash
python3 scripts/upscale-stills.py
```

That writes a 1530×2720 PNG next to each JPEG that does not already have one, using Lanczos. It is a fallback so the pipeline runs. It is not the original export. Drop in the full-resolution PNGs when you have them. The script keeps any existing PNG. Pass `--force` to replace it with a new upscale of the JPEG.

`examples/procedure-ad/depth.py` uses S01, S05, S10, and S11. If the PNG is missing it upscales the JPEG in memory and prints a note.

S13–S16 are not in this folder. The cinematic build falls back to a reference photograph when that file exists under `assets/reference-photos/` (with its `<stem>.credit.json` sidecar, see that folder's CREDITS.md), to a generated still for S15, or to a drawn placeholder when the reference photograph is not in the kit.
