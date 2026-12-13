# thatswhy3d-video-kit

A public kit for short, realistic 3D motion ads. The worked example is an 18.5 second vertical dental procedure film: depth-parallax stills cut against a procedural Three.js tooth, with type on the beat and a synthesized score.

The dental story is the example, not the limit. Swap the hero, the stills, and the words. The clock, the grade, and the QA loop stay. See [docs/adapting.md](docs/adapting.md).

This film is an educational illustration. It is not medical advice, and it does not include a patient radiograph or a scan.

## Preview

[![Procedure ad, frame at 9 seconds](media/preview-poster.jpg)](media/preview.mp4)

[media/preview.mp4](media/preview.mp4) is the procedure ad at 1080×1920, 30 fps, 18.5 s (555 frames), H.264 and AAC, about 5 MB. The poster is one frame from that file.

## What is in the box

```
examples/procedure-ad/        18.5 s flagship (Three.js, depth, music)
examples/treatment-motion/    30 s silent SVG motion graphic
examples/cinematic-stills/    39 s stills edit, shots.json, image prompts
examples/treatment-explainer/ explainer setup only (never rendered)
prompts/originals/            Codex briefs from the production
prompts/templates/            the same jobs, with {{PLACEHOLDERS}}
skills/                       briefs, shots, 3D, depth, music, encode, QA, image prompts
scripts/                      setup, weights, JPEG upscale, optional narration
docs/                         inventory, rendering, stills, adapting
licenses/                     OFL texts for the two fonts, MIT text for three.js
assets/flow/reference/        small generated insets
assets/reference-photos/      credits only — the photographs are not included
media/preview.mp4
```

## Toolchain

| Piece | Used for | Project |
|---|---|---|
| [Three.js](https://github.com/mrdoob/three.js) 0.180 | Procedural PBR tooth, instruments, studio | `examples/procedure-ad/src` |
| [GSAP](https://github.com/greensock/GSAP) 3.15.1 | Paused, frame-sampled timelines | every example |
| [HyperFrames](https://github.com/heygen-com/hyperframes) 0.10.41 | Composition lint and, for C, the render | each `package.json` |
| [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) Small | 2.5D parallax from stills | ONNX from [onnx-community/depth-anything-v2-small](https://huggingface.co/onnx-community/depth-anything-v2-small) |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Optional local narration | weights from [Kokoro-82M ONNX](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Loudness, H.264, AAC | system binary |
| [Codex CLI](https://github.com/openai/codex) 0.177.4 | Wrote and rendered the films | model `gpt-6.3-astra`, reasoning high |

Also used: Node 22.19+, esbuild 0.28, puppeteer-core 26, Chrome or Chromium (SwiftShader by default), Pillow, NumPy, ONNX Runtime. Nano Banana 3 in Google Flow made still images only. Motion was never generated there. One reference still, `cbct-unit.jpg`, was made with Grok Bot's built-in image generation.

Versions and the render each piece actually used are in [docs/inventory.md](docs/inventory.md) and [docs/rendering.md](docs/rendering.md).

## How the run was coordinated

Grok Bot wrote the briefs, started Codex on each one, sent still prompts to Flow, and checked extracted frames after every render. When a measurement failed, it sent a shorter fix and ran Codex again. Codex wrote the code. The bot did not replace Three.js, HyperFrames, or FFmpeg. The full loop is in [docs/orchestration.md](docs/orchestration.md).

## Quickstart

You need Node 22.19.0 or newer, Python 3 with `venv`, FFmpeg, curl, and Chrome or Chromium. The scripts find `google-chrome`, `google-chrome-stable`, `chromium`, or `chromium-browser` on `PATH`. Set `CHROME_BIN` only if the browser is somewhere else.

```bash
bash scripts/setup.sh
bash scripts/download-models.sh
python3 scripts/upscale-stills.py
npm run smoke:procedure-ad
```

`setup` creates `.venv`, installs `requirements.txt`, and runs `npm ci` in each example. The other scripts use `.venv` on their own, so there is nothing to activate. `download-models` fetches Depth Anything V2 Small (about 99 MB) from Hugging Face and links it into the procedure ad. `upscale-stills` writes 1530×2720 PNGs next to the shipped 765×1360 JPEGs when the PNG is missing. An existing PNG is kept unless you pass `--force`. The smoke command runs depth, music, the esbuild bundle, HyperFrames lint, and captures three 3D plates plus three composite frames.

The full 18.5 s film, 435 3D plates (frames 60–224 and 285–554) plus 555 composite frames, is:

```bash
npm run render:procedure-ad
```

That writes `out/E_procedure_ad.mp4` and a QA log in `examples/procedure-ad/qa/verification.log`. `REUSE_PLATES=1 npm run render:procedure-ad` skips the 3D pass when `examples/procedure-ad/frames/` already holds all 435 plates, and stops with a message if any are missing. `FFMPEG_THREADS` (default 4) sets the encoder threads.

Other films:

```bash
npm run render:treatment-motion   # out/C_treatment_motion.mp4
npm run render:cinematic          # out/C_cinematic.mp4
```

Optional narration (not used by the procedure ad). It needs the kit virtualenv on Python 3.10–3.13 (kokoro-onnx 0.6.1 rejects 3.14; tested on 3.13, 3.12 also supported). If your `python3` is 3.14, create `.venv` with `python3.13 -m venv .venv` before running setup.

```bash
bash scripts/download-models.sh --kokoro
.venv/bin/pip install -r requirements-tts.txt
npm run narrate -- "A short line." out/line.wav   # runs .venv/bin/python scripts/narrate.py
```

`narrate.py` opens the Kokoro model with onnxruntime graph optimisation capped at "extended". The default level segfaults on `model_q8f16.onnx`. Synthesis runs in a child process, so a native crash is reported as a failed narration instead of killing the caller, and the WAV only appears when complete. If narration fails on your machine, skip it: every example renders silently with on-screen captions. See [models/README.md](models/README.md).

`KIT_OFFLINE=1` blocks non-local Node network. `KIT_SANDBOX=1` keeps home and caches under `.runtime/`. Neither is required. Details are in [docs/rendering.md](docs/rendering.md).

## Stills

The cinematic render expects **1530×2720 PNGs** in `examples/cinematic-stills/stills/`, named as in `shots.json`. The repository ships half-size JPEGs. `scripts/upscale-stills.py` is the fallback. It keeps any PNG already on disk; pass `--force` to replace it. `depth.py` upscales in memory if the PNG is missing. Neither recreates the original export. [docs/stills.md](docs/stills.md) has the table.

## Adapting it

Copy `examples/procedure-ad`. Change the words in `src/show.js`, the hero in `src/model.js`, and the four parallax plates. Keep the paused timeline, the disclaimer on every frame, and the loudness check. [docs/adapting.md](docs/adapting.md) is the longer version. Brief templates are in `prompts/templates/`.

## License

MIT. See [LICENSE](LICENSE) and [CREDITS.md](CREDITS.md). Reference photographs are not in this repository. GSAP (installed from npm, not committed), the fonts (OFL-1.1) and three.js (MIT), texts in [licenses/](licenses/), and the model weights (Apache-2.0) keep their own terms.
