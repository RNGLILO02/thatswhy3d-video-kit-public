# Rendering

All of these are vertical 1080×1920 at 30 fps. Install once from the kit root:

```bash
bash scripts/setup.sh
bash scripts/download-models.sh
```

You need Node 22.19.0 or newer (HyperFrames refuses older versions), Python 3 with `venv`, FFmpeg, curl, and Chrome or Chromium (`CHROME_BIN` only if it is not on `PATH` as `google-chrome`, `google-chrome-stable`, `chromium`, or `chromium-browser`). The original film was encoded with FFmpeg 7.1. FFmpeg 6 is enough for the same commands (`loudnorm`, libx264, AAC).

| Example | Command | Output | Notes |
|---|---|---|---|
| Procedure ad | `npm run render:procedure-ad` | `out/E_procedure_ad.mp4` | Needs the depth model. Full run captures 435 3D plates (frames 60–224 and 285–554), then 555 composite frames. |
| Procedure ad, short check | `npm run smoke:procedure-ad` | sample JPEGs in `frames/` and `final/` | Depth, music, bundle, lint, three 3D plates and three composite frames. |
| Treatment motion | `npm run render:treatment-motion` | `out/C_treatment_motion.mp4` | Photographs are optional. Missing ones become placeholders. |
| Cinematic stills | `npm run render:cinematic` | `out/C_cinematic.mp4` | Upscales JPEGs to 1530×2720 PNGs when the PNG is missing. An existing PNG is kept. |
| Treatment explainer | none | none | Setup only. Not rendered. |

`REUSE_PLATES=1` on the procedure ad skips the 3D pass when `frames/` holds all 435 plates. It stops with a message if any is missing. `encode.sh` refuses to run until all 555 frames in `final/` exist.

On a machine using SwiftShader, a smoke capture measured about 1.8 s per 3D plate and about 0.5 s per composite frame. The full film is the same command as the smoke test, over 435 3D plates and 555 composite frames, so budget for that cost. `encode.sh` and `verify.py` run only after every `final/%04d.jpg` exists. They were not run against a partial capture.

There is no real radiograph, scan volume, or scan viewer in this repository. The bitewing in the treatment-motion and cinematic films is an invented diagram.

## Environment switches

| Variable | Effect |
|---|---|
| `CHROME_BIN` | Browser executable |
| `CHROME_GL=hardware` | Skip SwiftShader |
| `KIT_OFFLINE=1` | Node may open local sockets only. `npm ci` will not reach the registry. |
| `KIT_SANDBOX=1` | Home, temp, and caches stay under `.runtime/` |
| `OUT_DIR` | Where the mp4 is written. Default `out/` |
| `STILLS_DIR` | Override the stills folder for depth or for a swap test |
| `SMOKE=1` | Procedure ad stops after a few frames |
| `REUSE_PLATES=1` | Procedure ad skips the 3D pass |
| `FFMPEG_THREADS` | Encoder threads for the procedure ad. Default 4 |
| `KOKORO_ORT_OPT`, `KOKORO_THREADS` | Narration only. See `models/README.md` |

`scripts/kit-env.sh` is what each example `env.sh` sources. Offline mode is opt-in. The old pattern of forcing a dead proxy and a fake home directory is not the default.
