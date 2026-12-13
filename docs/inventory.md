# Inventory

Paths are relative to the kit root.

| Path | What it is |
|---|---|
| `media/preview.mp4` | Procedure ad, compressed, 1080×1920, 18.5 s, about 5 MB |
| `examples/procedure-ad/` | Flagship. Three.js hero, depth parallax, synthesized music |
| `examples/treatment-motion/` | 30 s silent motion graphic, SVG anatomy |
| `examples/cinematic-stills/` | 39 s edit driven by stills. `shots.json` is the cut list |
| `examples/treatment-explainer/` | Explainer setup only. No composition |
| `prompts/originals/` | Codex briefs from the production, with kit paths |
| `prompts/templates/` | The same jobs, with product placeholders |
| `prompts/image-prompts.json` | Still manifest. Reference-photo URLs are not stored. Authors are not stored |
| `docs/treatment-storyboard.md` | Scene list for the motion graphic and the explainer |
| `skills/` | Agent notes for briefs, shots, 3D, depth, music, encode, QA, image prompts |
| `scripts/` | Setup, model download, JPEG upscale, optional narration, secret scan |
| `assets/flow/reference/` | Small generated insets |
| `assets/reference-photos/` | Where optional photographs would go. The files are not here |

Not in this repository, on purpose:

- `node_modules`, the Python virtualenv, and model weights (download them)
- Rendered frames, wavs, and the full master (the preview is the public encode)
- Reference photographs
- Any real radiograph, scan volume, or detection markup

## Versions used to make the film

| Tool | Version |
|---|---|
| Codex CLI | 0.177.4, model `gpt-6.3-astra`, reasoning effort high |
| Node.js | 22.19.0 or newer (HyperFrames minimum). The production machine was Node 24.22 / npm 11.21 |
| HyperFrames | 0.10.41 |
| GSAP | 3.15.1 |
| Three.js | 0.180.0 |
| esbuild | 0.28.2 |
| puppeteer-core | 26.1.0 |
| Python | 3.12 or 3.13. numpy, pillow, onnxruntime. See `requirements.txt` |
| FFmpeg | 7.1 in production. 6.x runs the same scripts |
| Browser | Chrome or Chromium, headless, SwiftShader unless `CHROME_GL=hardware` |
| Depth | Depth Anything V2 Small, ONNX, from onnx-community on Hugging Face |
| Speech | Kokoro-82M q8, voice `bm_george`, optional |
| Stills | Nano Banana 3 in Google Flow, images only. `assets/flow/reference/cbct-unit.jpg` was generated with Grok Bot's built-in image generation |

Each example has its own `package.json` and lockfile, so `npm ci` reproduces the Node side.
