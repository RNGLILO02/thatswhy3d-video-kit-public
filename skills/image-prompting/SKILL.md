---
name: image-prompting
description: Write still-image prompts for Nano Banana 3 in Google Flow. Use when a shot needs a photoreal plate and the motion will be added later.
---

# Image prompting

Stills are images only. Google Flow / Nano Banana 3 does not animate these films. Camera moves, parallax, and type are added in HyperFrames or Three.js. The prompts that were used sit on each shot in `examples/cinematic-stills/shots.json` (`flow_prompt`) and, for the earlier insets, in `prompts/image-prompts.json`.

## One still, one job

Ask for a single frame, vertical 9:16 (or 1:1 for an inset), and the subject in the middle band so type can sit above and below. State the lens (a 40–105 mm feel), the grade (teal shadows, amber highlights), and the set so shots cut together. Repeat the negatives from `look_bible.negative`: no text, logos, numbers, faces, bare hands unless the shot is only a glove, no blood, no identifiers.

## Do not name a commercial model

Describe the object (a high-speed handpiece, an upright imaging unit, a curing light). If you name a product, the still becomes an ad for that product and the kit cannot ship it. "No markings" belongs in the prompt.

## Resolution

Ask for the largest still the tool will return, then keep a 1530×2720 PNG for the render. The JPEGs in this repository are half-size copies. `scripts/upscale-stills.py` is the fallback, not the master. See `docs/stills.md`.

## After the image lands

Read the file before you composite it. Reject extra fingers, fused tools, text, and anything that looks like a real patient. Then point `shots.json` `filename` at the PNG and render. The image tool is done.
