# Cinematic stills

39 seconds, 1080×1920, silent. The same two treatments as the motion graphic, told with stills and camera moves.

## Render

```bash
bash scripts/setup.sh
python3 scripts/upscale-stills.py
npm run render:cinematic
```

`render.sh` upscales the shipped JPEGs to 1530×2720 PNGs when those PNGs are missing, rebuilds `film/index.html`, checks timing, renders, sets square pixels, and writes `out/C_cinematic.mp4` plus `out/C_cinematic_credits.txt`. An existing PNG is kept. `python3 scripts/upscale-stills.py --force` replaces it.

S01–S12 are the generated stills in `stills/`. S13–S16 were not generated. The build uses a reference photograph when you add one, the generated articulating-paper still for S15, a crop of S07 for S16, or a drawn placeholder when the reference file is absent. See `stills/README.md`.

To swap a real plate in, add a PNG with the `shots.json` filename under `stills/` and run `render.sh` again. `python3 test_swap.py` checks that logic without keeping scratch files.

## Files

`shots.json` is the cut list, durations, captions, and image prompts. `sources.py` resolves plates. `media.py` grades and crops. `build.py` writes the composition. Edit `look.css` and `motion.js` here. The film folder is rebuilt.
