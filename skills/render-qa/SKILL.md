---
name: render-qa
description: Check a finished vertical ad for motion, disclaimer, timing, and loudness, then send a short fix brief. Use after every render, including smoke frames.
---

# Render QA

A render is not done because the process exited 0. `examples/procedure-ad/verify.py` is the gate for the flagship. `examples/treatment-motion/verify.sh` and `examples/cinematic-stills/verify.py` are the gates for the other films.

## Procedure ad

`verify.py` asserts:

- 1080×1920, 30 fps, H.264, yuv420p, 555 frames, duration 18.5 s
- AAC, 48 kHz, stereo
- Integrated loudness within 1 LU of −14, true peak at or under −1 dBFS
- The disclaimer region stays bright on every decoded frame
- Neighbouring sample frames inside a 3D beat actually differ
- Three contact sheets land in `qa/`

Look at the contact sheets. Reject a black frame, a flat-shaded tooth, type through the subject, or a disclaimer that fades out.

## Smoke before the long render

`SMOKE=1 ./render.sh` captures three 3D frames and three composite frames. Open them. If the tooth is black, fix lighting before you spend a full 555-frame pass. Software GL is slow. That is not a reason to skip the check.

## Loop

1. Render.
2. Run the verify script.
3. Extract the failing frames.
4. Write a follow-up that names the file, the bad frame numbers, and the measurement. Do not reopen the whole story.
5. Re-render the smallest pass that fixes it (`REUSE_PLATES=1` when only type or grade changed).

`qa/iterations/` shows that loop as it was run on this film. The scripts are a record. New fixes belong in `src/`, then a render.
