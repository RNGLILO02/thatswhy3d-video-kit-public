# Treatment motion

Silent HyperFrames film, 900 frames at 30 fps. The two examples cut at frame 450. The closing credits start to appear at frame 829 and hold through 899.

## Render

```bash
bash scripts/setup.sh
npm run render:treatment-motion
```

That runs `prepare.py`, `build.py`, and HyperFrames. Output: `out/C_treatment_motion.mp4` and `out/C_credits.txt` (or both under `$OUT_DIR`).

`prepare.py` scales insets into `film/`. Generated stills come from `assets/flow/reference/`. Reference photographs are not in the kit. Missing photographs become flat placeholders and are named as such in the credits, with no photo license claimed. Put real files in `assets/reference-photos/` using the names in that folder's credits table if you want the original insets, each with a `<stem>.credit.json` sidecar giving creator, source URL and license; `prepare.py` stops if one is missing. The closing card and `C_credits.txt` are generated from the insets actually used. Both `render.sh` and `prepare.py` honour `OUT_DIR`.

```bash
python3 prepare.py
python3 build.py
node margins.mjs
npx hyperframes check film --samples 18 --no-browser-gpu
bash verify.sh
```

`verify.sh` expects a finished `out/C_treatment_motion.mp4`.

`KIT_OFFLINE=1` and `KIT_SANDBOX=1` are optional. See `scripts/kit-env.sh`.

## Edit

SVG sources, `look.css`, `build.py`, and the timings in `motion.js`. `build.py` rewrites `film/index.html`. The storyboard is `docs/treatment-storyboard.md`.
