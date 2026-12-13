# Stills

Generated stills are images only. The motion is added later, in HyperFrames or in the Three.js depth warp. No patient radiograph or scan is in this kit. The bitewing in the cinematic film is an invented diagram from `examples/treatment-motion/molar.svg`.

## Size

| What you have | Size | Role |
|---|---|---|
| `examples/cinematic-stills/stills/S01`–`S12` `.jpg` | 765×1360 | Shipped preview stills |
| Same names as `.png` | 1530×2720 | What `shots.json` and a pixel-matched render expect |
| `assets/flow/reference/*.jpg` | about 1024 px | Insets for the motion graphic |

1530×2720 is 9:16 at the resolution the stills were made. The JPEGs are exactly half of that on each edge.

```bash
python3 scripts/upscale-stills.py
python3 scripts/upscale-stills.py --force
```

Lanczos upscale is a fallback for a JPEG that has no PNG yet. An existing PNG is kept, including a full-resolution export you dropped in, even when that file is older than the JPEG or a different size. `--force` replaces those PNGs with a new upscale of the JPEG. `python3 scripts/test_upscale_stills.py` checks both paths on a throwaway directory. `examples/procedure-ad/depth.py` prints a note and upscales in memory if it only finds a JPEG.

## Which stills the procedure ad uses

S01 and S05 from 0–2 s. S10 and S11 from 7.5–9.5 s. The rest of that film is procedural 3D, not plates.

## Swapping a product

Keep the filenames stable or update both `shots.json` and `depth.py`. Prompts for new stills are in `shots.json` under `flow_prompt`, with a reusable pattern in `skills/image-prompting/SKILL.md`.
