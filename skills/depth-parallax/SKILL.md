---
name: depth-parallax
description: Turn a still into a 2.5D camera move with Depth Anything V2 Small and a Three.js depth warp. Use when a plate should move without a full 3D scene.
---

# Depth parallax

`examples/procedure-ad/depth.py` runs Depth Anything V2 Small (ONNX, CPU) on four stills. `src/photo.js` samples the color and the depth in a shader and shifts the UV by depth so a push-in feels like a camera, not a zoom of a flat card.

## Weights

```bash
bash scripts/download-models.sh
```

The file is `onnx/model.onnx` from `onnx-community/depth-anything-v2-small` on Hugging Face. It is about 99 MB and is not committed. The script links it to `examples/procedure-ad/models/depth.onnx`.

## Input size

The shader was tuned on 1530×2720 plates. The kit ships 765×1360 JPEGs. `depth.py` resamples to 1530×2720 when it has to, writes a 1350×2400 JPEG for the page, and a blurred depth PNG. Run `python3 scripts/upscale-stills.py` if you want the PNG on disk. See `docs/stills.md`.

The network input in this project is 392×700, ImageNet mean and std, NCHW float32. The depth is percentile-normalized and blurred (more on the dye shot) so the warp does not shimmer on specks.

## Limits

Say this in the film notes: parallax does not invent hidden pixels. A push that is too strong tears the edges. The uniforms in `photo.js` (`move`, `dir`, `scale`, `px`) are per-shot. Change them when the subject is not where the dental plates were.

## Fallback

If the ONNX file is missing, the render stops with the download command. Do not silently skip the depth pass and ship a static card labeled as parallax.
