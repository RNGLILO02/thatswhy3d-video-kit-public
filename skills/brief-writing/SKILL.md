---
name: brief-writing
description: Write a Codex brief that produces one short vertical motion film. Use when drafting prompts for a coding agent that must render, not just describe, a 1080x1920 ad.
---

# Brief writing

A brief is a contract. The coding agent should be able to finish without asking what the film is. The briefs that produced this kit are in `prompts/originals/`. Product-agnostic versions are in `prompts/templates/`.

## Put these in every brief

- One output path, one duration range, 1080×1920, 30 fps, H.264 yuv420p, AAC if there is sound.
- The project directory. Tell the agent to keep caches inside the kit.
- What is already on disk (stills, SVG, an earlier edit) and what must not be overwritten.
- The on-screen lines, including the disclaimer, and how long the end card holds.
- The check: ffprobe fields, loudness, and a list of frames to look at. Say what "moving" means (neighbouring frames differ).
- What is forbidden: identifiers, logos, gore, downloaded copyrighted meshes, hosted speech APIs if narration is local.

## Make the picture specific

"Cinematic" is not a brief. Name the lens feel, the grade, the number of shots, and the cut points in seconds. For 3D, name the materials (clearcoat enamel, wet gum, metal instruments) and the beats (grip, lift, heal). For stills, say images only, then list the camera move that will be added in post.

## One job per run

Planning, stills, and rendering were separate briefs. A plan run writes `shots.json` and stops. A render run reads that file and does not invent a new story. When a render fails QA, the follow-up names the failed check and the files to edit. It does not restate the whole film.

## Hand-off

Point at `skills/` for shot planning, Three.js, depth, music, encode, and QA. Do not point at a home-directory skill path.
