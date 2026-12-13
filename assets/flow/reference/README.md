# Generated reference stills

Small AI-generated JPEGs, generated as still images only. Each one's prompt, generator and use are recorded in `prompts/image-prompts.json`.

- `surgical-handpiece`, `detector-dye`, `etch-and-bond`, `articulating-paper`: Nano Banana 3 in Google Flow. Identification insets in the treatment-motion example; `articulating-paper.jpg` is also the S15 fallback in the cinematic example.
- `cbct-unit.jpg`: Grok Bot's built-in image generation, from the exact generic prompt saved under id `cbct-unit`. It is planned for shot D02 of the treatment explainer storyboard (`docs/treatment-storyboard.md`), which has no render, so no shipped film shows it. It is a generic, unbranded imaging unit for layout reference. Do not present it as a specific commercial model.

`examples/treatment-motion/prepare.py` accepts either a JPEG or a PNG with the same stem.
