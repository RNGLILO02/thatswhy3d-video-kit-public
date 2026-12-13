# Procedure ad

18.5 seconds, 1080×1920, 30 fps. 555 frames. This is the flagship film. A compressed copy is at [`../../media/preview.mp4`](../../media/preview.mp4).

The picture is an educational illustration. Tissue closure and the filling are simplified morphs. Instrument spin is slowed so it reads. Depth parallax does not invent hidden scenery.

## Render

From the kit root, after `bash scripts/setup.sh` and `bash scripts/download-models.sh`:

```bash
npm run render:procedure-ad
```

Or from this directory:

```bash
./render.sh
```

`REUSE_PLATES=1 ./render.sh` composites again from the Three.js plates already in `frames/` (frames 60–224 and 285–554, 435 files). It stops with a message if any plate is missing, for example after a smoke run. Both write `out/E_procedure_ad.mp4` at the kit root, plus `qa/verification.log`, `qa/loudness.txt` and `qa/review*.jpg` here. `FFMPEG_THREADS` (default 4) sets the encoder threads.

`SMOKE=1 ./render.sh` (or `npm run smoke:procedure-ad`) runs depth, music, the esbuild bundle, HyperFrames lint, and captures three 3D plates (frames 60–62) plus three composite frames (0–2). Use it to prove the toolchain. The full film is the command without `SMOKE`.

Chrome or Chromium is required. `google-chrome`, `google-chrome-stable`, `chromium`, and `chromium-browser` are found on `PATH`. Set `CHROME_BIN` only if the browser is elsewhere. Software GL is the default (`CHROME_GL=swiftshader`). Set `CHROME_GL=hardware` on a machine with a GPU. `KIT_OFFLINE=1` blocks non-local Node network. `KIT_SANDBOX=1` keeps home and caches under `.runtime/`. Neither is required.

## What the script does

1. `depth.py` runs Depth Anything V2 Small on S01, S05, S10, and S11 and writes `film/s*.jpg` plus `film/d*.png`.
2. `music.py` synthesizes a 120 BPM bed and transition hits, then loudness-normalizes to about −14 LUFS.
3. `build.sh` bundles `src/show.js` and `src/plates.js` with esbuild and copies GSAP from `node_modules` into `film/`.
4. `npx hyperframes lint film`.
5. Pass 1 captures the 3D plates at width 864.
6. Pass 2 composites parallax, 3D, and titles at 1080×1920.
7. `encode.sh` checks that all 555 frames in `final/` exist, writes H.264 CRF 18 and AAC 256 kb/s, then `verify.py` checks the streams, loudness, and the disclaimer on all 555 frames.

Timeline: 0–2 s parallax (S01, S05); 2–7.5 s 3D extraction; 7.5–9.5 s parallax (S10, S11); 9.5–15.5 s 3D drill, fill, cure, polish; 15.5–18.5 s hero tooth and end card.

## Edit

Change `src/`, then re-render. `src/studio.js` is lighting, camera, contact shading, depth of field, and motion blur. `src/model.js` and `src/tools.js` build the tooth, ridge, neighbours, and instruments with no external mesh. `src/photo.js` is the depth-warp. `src/show.js` is titles, flares, and grade. `qa/iterations/` holds the historical edit scripts, not the render entry point.
