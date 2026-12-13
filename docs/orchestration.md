# How the agents were run

Grok Bot coordinated the production. It did not replace the renderer.

1. It wrote a Codex brief per piece (`prompts/originals/`). Each brief names the duration, frame size, files to create, what must not appear on screen, and how the result will be checked.
2. It started Codex CLI 0.177.4 with model `gpt-6.3-astra`, reasoning effort high, workspace-write sandbox, network on, and the brief on stdin:

```bash
codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -s workspace-write \
  -c sandbox_workspace_write.network_access=true --skip-git-repo-check \
  -C <project-root> < prompts/originals/<piece>.txt
```

3. For stills, it sent the image prompts to Google Flow (Nano Banana 3) and saved only images. Motion was never generated in that step. `cbct-unit.jpg` was later regenerated from its saved prompt with Grok Bot's built-in image generation.
4. After each render it extracted frames, looked at them, and checked the measurements in `verify.py` or `verify.sh` (disclaimer hold, cut timing, loudness, motion between neighbouring frames).
5. When a check failed, it wrote a shorter follow-up and ran Codex again. `examples/procedure-ad/qa/iterations/` is that loop, kept as scripts.

Codex wrote the compositions and the render scripts. HyperFrames, Three.js, Depth Anything V2, and FFmpeg made the frames. Kokoro was available for narration. The procedure ad does not use a voice.

The same split works on another product. The coordinator writes the brief and rejects bad frames. The coding agent implements one piece. The image tool returns stills only. The QA script is the gate, not a screenshot in a chat.
