# Adapting this kit to another product

The dental film is the worked example. The pipeline does not depend on teeth. A product ad is the same shape: a few real-looking stills, one procedural hero, type on the beat, and a mix you can measure.

## Keep

- Vertical 1080×1920, 30 fps, full bleed.
- One paused GSAP timeline sampled by frame. No `Date.now()` inside the picture.
- A disclaimer line that is actually on every frame, checked by decoding pixels, not by hoping.
- Loudness around −14 LUFS and a true peak at or under −1 dBFS.
- Original geometry, original music, and stills you have the right to use.

## Change

1. Copy `examples/procedure-ad`.
2. Rewrite the beats in `src/show.js` (the words and the times).
3. Replace the hero in `src/model.js` and the tools in `src/tools.js`. Keep `src/studio.js` until the lighting is wrong for the new object. MeshPhysicalMaterial, a room environment, a key and a rim, and a shallow depth of field are what make the object read as a product shot.
4. Swap the four parallax plates. Point `depth.py` at the new stills. Update the shader uniforms in `src/photo.js` only if the subject sits in a different part of the frame.
5. Retune `music.py` if the cut points move. Hits should land on the type, not between beats.
6. Run the QA loop in `skills/render-qa/SKILL.md` before you call it done.

## Prompts

`prompts/templates/` are product-agnostic briefs with `{{PLACEHOLDERS}}`. `prompts/originals/` are the briefs that produced this dental film, with kit paths and without home-directory paths. Read both. The template tells you the shape. The original shows how specific a brief has to be before the renderer stops guessing.

## What not to import

Do not add radiographs, scan volumes, patient identifiers, or someone else's product renders. The procedural model is there so the hero does not depend on a downloaded mesh.
