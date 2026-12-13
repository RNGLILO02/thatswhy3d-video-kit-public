---
name: threejs-procedural
description: Build a procedural PBR product shot in Three.js and sample it frame-by-frame in headless Chrome. Use for the hero of a short ad when you must not ship an external mesh.
---

# Procedural 3D

The procedure ad has no downloaded model. `examples/procedure-ad/src/model.js` builds a molar, roots, a ridge, and neighbours. `src/tools.js` builds forceps and a handpiece. `src/studio.js` lights them. `src/plates.js` is the 3D pass entry. `capture.mjs` asks Chrome for one JPEG per frame.

## Materials

Use `MeshPhysicalMaterial`. Enamel wants transmission, thickness, sheen, and clearcoat. Gum wants clearcoat and a little normal noise so it is not a plastic blob. Instruments want metalness with a brushed or chrome roughness. `RoomEnvironment` through `PMREMGenerator` plus a key and a rim read as a studio. Soft shadows matter more than a high polygon count.

## Motion

Drive everything from the GSAP timeline's paused time, which `show.js` maps to a frame index. Do not use `performance.now()` or `Date.now()` inside the scene. The capture loop calls `window.frame(n)`.

Motion blur in this film comes from projected vertex velocity, not from the camera shutter. Depth of field is a post effect. If software GL is too slow, lower the sample count before you drop the output resolution. The master is still 1080×1920. The 3D pass is rendered narrower (864) and scaled up under the type.

## Headless

`scripts/chrome.mjs` launches Chrome or Chromium with SwiftShader unless `CHROME_GL=hardware`. Set `CHROME_BIN` when the binary is not on `PATH`. The page is a local file. `build.sh` bundles the scene with esbuild so the browser does not import bare `three` from the network.

## Replacing the hero

Keep studio.js. Replace the geometry functions and the beat times in `show.js`. A bottle, a shoe, or a handset wants the same three-light studio and the same frame clock. Read `docs/adapting.md`.
