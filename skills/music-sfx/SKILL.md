---
name: music-sfx
description: Synthesize a short music bed and transition hits in NumPy and loudness-normalize with FFmpeg. Use when an ad needs original audio and no music library.
---

# Music and effects

`examples/procedure-ad/music.py` is a self-contained 18.5 s cue at 120 BPM and 48 kHz. Kick, clap, hat, bass, plucked notes, and whooshes are oscillators and filtered noise with a fixed seed (`default_rng(1284)`), so a re-run is the same file.

## Mix targets

The procedure ad aims for about −14 LUFS integrated and a true peak at or under −1 dBFS. `music.py` runs FFmpeg `loudnorm` twice: once to measure, once with the measured values and `linear=true`, writing `mix.wav` as 24-bit PCM. `encode.sh` wraps that in AAC at 256 kb/s. `verify.py` reads an ebur128 report and fails the file if the peak or the integrated loudness is outside the window.

## Picture sync

Hits sit on the type beats listed in `show.js` (the `swish` and `hit` calls around 1, 2, 7.5, 9.5, 15.5 seconds, and the rest of that list). If you move a title, move the hit. Whooshes start slightly before the cut.

## Narration

The procedure ad has no voice. Optional speech is Kokoro-82M, local, voice `bm_george`:

```bash
bash scripts/download-models.sh --kokoro
.venv/bin/pip install -r requirements-tts.txt
.venv/bin/python scripts/narrate.py "Line of narration." out/line.wav
```

`narrate.py` builds the onnxruntime session itself with graph optimisation capped at "extended", because the default "all" level segfaults on `model_q8f16.onnx`. If narration fails anyway, it is optional: keep the captions and render silently.

Do not send narration to a hosted speech API. Mix the voice under the bed and re-check loudness after the mix, not before.
