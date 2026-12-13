# Credits

thatswhy3d-video-kit is released under the MIT license (see [`LICENSE`](LICENSE)). That covers the kit's own code, docs, prompts, SVG art, synthesized music, and the media listed below as "this kit". Third-party pieces keep their own terms. Versions are the ones pinned in the lockfiles or used to make the film.

## Files committed in this repository that are not original to the kit

| File | What | Version | License | Source |
|---|---|---|---|---|
| `examples/*/film/manrope.woff2` (3 identical copies) | Manrope variable font, Latin subset, weight axis | `@fontsource-variable/manrope` 5.3.2 (`files/manrope-latin-wght-normal.woff2`, byte-identical) | SIL Open Font License 1.1. Copyright 2019 The Manrope Project Authors. Full text: [`licenses/OFL-1.1-Manrope.txt`](licenses/OFL-1.1-Manrope.txt) | https://github.com/googlefonts/manrope via https://fontsource.org/fonts/manrope |
| `examples/procedure-ad/film/plex.woff2` | IBM Plex Mono 500, Latin subset | `@fontsource/ibm-plex-mono` 5.3.2 (`files/ibm-plex-mono-latin-500-normal.woff2`, byte-identical) | SIL Open Font License 1.1. Copyright 2017 IBM Corp. Full text: [`licenses/OFL-1.1-IBM-Plex-Mono.txt`](licenses/OFL-1.1-IBM-Plex-Mono.txt) | https://github.com/IBM/plex via https://fontsource.org/fonts/ibm-plex-mono |

The fonts are unmodified subsets as published by Fontsource. Under the OFL they may be bundled and redistributed with software, must keep their copyright notice and license, and may not be sold on their own. If you modify a font, check the upstream repository for Reserved Font Names before you keep its name.

GSAP is **not** committed. Each example installs `gsap` 3.15.1 from npm (pinned in its `package-lock.json`, resolved from registry.npmjs.org), and each rendered example's build copies `node_modules/gsap/dist/gsap.min.js` into its `film/` folder unchanged, upstream header included. Those copies are git-ignored. GSAP is used under its Standard "No Charge" License: https://gsap.com/standard-license.

## Libraries installed by `scripts/setup.sh` (not committed)

Node packages, one lockfile per example:

| Package | Version | License | Used for | Source |
|---|---|---|---|---|
| `three` | 0.180.0 | MIT. Full text: [`licenses/MIT-three.js.txt`](licenses/MIT-three.js.txt); the build also prepends it to each generated bundle | Procedural PBR tooth, instruments, studio (bundled into `film/show.js` and `film/plates.js` at build time) | https://github.com/mrdoob/three.js |
| `gsap` | 3.15.1 | GSAP Standard "No Charge" License (proprietary, by Webflow). Not an open-source license. | Paused, frame-sampled timelines in every example | https://gsap.com/standard-license, https://github.com/greensock/GSAP |
| `hyperframes` | 0.10.41 | Apache-2.0 | Composition lint; renders the treatment-motion and cinematic films | https://github.com/heygen-com/hyperframes |
| `esbuild` | 0.28.2 | MIT | Bundles `src/` for the procedure ad | https://github.com/evanw/esbuild |
| `puppeteer-core` | 26.1.0 | Apache-2.0 | Drives headless Chrome for frame capture | https://github.com/puppeteer/puppeteer |
| `@fontsource-variable/manrope` | 5.3.2 | OFL-1.1 | Source of `manrope.woff2` | https://github.com/fontsource/font-files |
| `@fontsource/ibm-plex-mono` | 5.3.2 | OFL-1.1 | Source of `plex.woff2` | https://github.com/fontsource/font-files |
| `sharp` (via `hyperframes`) | 0.35.6 | Apache-2.0 | Image processing inside the HyperFrames CLI | https://github.com/lovell/sharp |
| `@img/sharp-libvips-<platform>` (via `sharp`) | 1.3.5 | LGPL-3.0-or-later. Prebuilt libvips shared library and its dependencies | Native image library loaded by `sharp` | https://github.com/lovell/sharp-libvips, https://github.com/libvips/libvips |

GSAP's terms let you use and reproduce it for websites, apps and digital interfaces at no charge. They forbid removing or altering its proprietary notices and using it in a no-code visual animation builder that competes with Webflow. This kit is neither. Read the license yourself before you ship a product built on it.

Python packages (`requirements.txt`, `requirements-tts.txt`), installed into `.venv`:

| Package | Version tested | License | Used for | Source |
|---|---|---|---|---|
| NumPy | 2.5.5 | BSD-3-Clause (with bundled 0BSD, MIT, Zlib, CC0-1.0 parts) | Depth maps, music synthesis, QA | https://numpy.org |
| Pillow | 13.0.0 | MIT-CMU | Still upscale, contact sheets | https://python-pillow.org |
| ONNX Runtime | 1.32.0 | MIT | Runs Depth Anything V2 and Kokoro | https://github.com/microsoft/onnxruntime |
| kokoro-onnx (optional) | 0.6.1 | MIT | Local narration | https://github.com/thewh1teagle/kokoro-onnx |
| soundfile (optional) | 0.14.0 | BSD-3-Clause. Its wheel bundles libsndfile (`_soundfile_data/`), LGPL-2.1-or-later | Writes narration WAVs | https://github.com/bastibe/python-soundfile, https://github.com/libsndfile/libsndfile |
| onnx (optional) | 1.23.2 | Apache-2.0 | Pulled in for narration | https://github.com/onnx/onnx |
| phonemizer (optional, via kokoro-onnx) | 3.6.0 | GPL-3.0-or-later | Text to phonemes | https://github.com/bootphon/phonemizer |
| espeakng-loader (optional, via kokoro-onnx) | 0.2.4 | ships the eSpeak NG library, GPL-3.0-or-later | Phoneme backend | https://github.com/thewh1teagle/espeakng-loader, https://github.com/espeak-ng/espeak-ng |

### Native libraries pulled in by setup

These are **installed** on your machine by `npm ci` and `pip install`. They are **not distributed** in this repository, and the kit does not modify them.

| Component | Arrives with | License |
|---|---|---|
| libvips and its bundled dependencies | `@img/sharp-libvips-<platform>` (npm, via `hyperframes` → `sharp`) | LGPL-3.0-or-later for libvips. The bundled dependencies keep their own licenses, which include LGPL, MPL-1.1 (Cairo) and permissive terms; the package's README and `versions.json` list every library and its license. |
| libsndfile | `soundfile` wheel (optional narration extras) | LGPL-2.1-or-later |
| eSpeak NG | `espeakng-loader` (optional narration extras) | GPL-3.0-or-later |
| phonemizer | `kokoro-onnx` (optional narration extras) | GPL-3.0-or-later |

The LGPL and MPL libraries are loaded as unmodified shared libraries. The narration extras include GPL-3.0 components. If you redistribute a bundle that includes any of these (for example a container image or an installer with `node_modules` or `.venv`), their licenses apply to that bundle: ship their license texts and, for LGPL, MPL and GPL parts, offer the corresponding source.

## Model weights (downloaded by `scripts/download-models.sh`, not committed)

| Model | File | License | Where used | Source |
|---|---|---|---|---|
| Depth Anything V2 Small (ONNX export) | `onnx/model.onnx` → `models/depth-anything-v2-small.onnx` | Apache-2.0 (Small checkpoint only; the Base/Large/Giant checkpoints are CC BY-NC 4.0) | `examples/procedure-ad/depth.py` | https://huggingface.co/onnx-community/depth-anything-v2-small, base https://huggingface.co/depth-anything/Depth-Anything-V2-Small, paper arXiv:2406.09414 |
| Kokoro-82M v1.0 (ONNX, q8f16) and voice `bm_george` | `onnx/model_q8f16.onnx`, `voices/bm_george.bin` → `models/kokoro/` | Apache-2.0 | `scripts/narrate.py` (optional) | https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX, base https://huggingface.co/hexgrad/Kokoro-82M |

The Kokoro-82M model card lists CC BY training data (Koniwa, CC BY 3.0; SIWIS, CC BY 4.0). Check the card if you redistribute the weights.

## Tools on the machine (not vendored)

| Tool | License | Used for | Source |
|---|---|---|---|
| FFmpeg 7.1 (6.x also works) with libx264 | LGPL-2.1+, GPL-2.0+ when built with libx264 | Loudness, H.264 and AAC encode, QA probes | https://ffmpeg.org |
| Google Chrome or Chromium | Chrome: Google terms; Chromium: BSD-3-Clause and others | Headless frame capture (SwiftShader by default) | https://www.chromium.org |
| Node.js 22.19+ | MIT | Build and capture scripts | https://nodejs.org |
| Python 3.12 / 3.13 | PSF-2.0 | Depth, music, stills, QA | https://www.python.org |
| Codex CLI 0.177.4 | Apache-2.0 | Wrote and rendered the films. Not needed to run the kit | https://github.com/openai/codex |

## Media made for this kit

- **Generated stills.** `examples/cinematic-stills/stills/S01–S12*.jpg` and `assets/flow/reference/*.jpg` except `cbct-unit.jpg` were generated as still images with Nano Banana 3 in Google Flow from the prompts in `examples/cinematic-stills/shots.json` and `prompts/image-prompts.json`. `assets/flow/reference/cbct-unit.jpg` was generated with Grok Bot's built-in image generation from the exact prompt saved for it in `prompts/image-prompts.json` (id `cbct-unit`). It is an illustration of a generic, unbranded panoramic/cone-beam imaging unit with no markings. The kit does not name it, and it must not be presented as any real product or model. All of these were re-encoded as JPEG without EXIF, XMP or comments. They are illustrative and fictional, not clinical records, and the films label them "Illustrative, AI-generated" on screen. Use of generated images is also subject to the terms of the service that made each one (Google's generative AI terms for the Flow stills).
- **Bitewing.** The bitewing in the treatment-motion and cinematic films is an invented SVG diagram (`examples/treatment-motion/molar.svg`, `#bitewing`). It is not a radiograph.
- **Music.** `examples/procedure-ad/music.py` synthesizes the score from scratch. No samples or third-party recordings are used.
- **Preview.** `media/preview.mp4` is a compressed encode of the procedure ad (1080×1920, 18.5 s, H.264 CRF 25, AAC). `media/preview-poster.jpg` is one frame from the film, for the README. Both are covered by this kit's MIT license, together with the GSAP, font and generated-image notes above.

## Photographs

Reference photographs used while making the treatment-motion and cinematic examples are **not included**. The expected filenames, subjects, and license families are in [`assets/reference-photos/CREDITS.md`](assets/reference-photos/CREDITS.md). If you download one, record its creator, source URL and license in a `<stem>.credit.json` sidecar next to it; the builds credit supplied photos from that file and refuse to render without it. Share-alike terms stay with adapted CC BY-SA images.
