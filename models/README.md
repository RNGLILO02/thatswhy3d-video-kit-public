# Model weights

Weights are not committed.

```bash
bash scripts/download-models.sh           # Depth Anything V2 Small (~99 MB)
bash scripts/download-models.sh --kokoro  # also Kokoro-82M q8f16 (~86 MB) plus the bm_george voice
```

Depth Anything V2 Small comes from [onnx-community/depth-anything-v2-small](https://huggingface.co/onnx-community/depth-anything-v2-small) (`onnx/model.onnx`, Apache-2.0). The download script links it to `examples/procedure-ad/models/depth.onnx`.

Kokoro-82M comes from [onnx-community/Kokoro-82M-v1.0-ONNX](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) (`onnx/model_q8f16.onnx` and `voices/bm_george.bin`, Apache-2.0). Narration is optional. The procedure ad does not use it.

## Narration notes

`scripts/narrate.py` works with these files on CPU (checked with kokoro-onnx 0.6.1, onnxruntime 1.32.0, numpy 2.5.5, Python 3.13; kokoro-onnx 0.6.1 supports Python 3.10–3.13). Two details matter:

- **Segfault.** kokoro-onnx opens the model with onnxruntime's default graph optimisation (`ORT_ENABLE_ALL`). On `model_q8f16.onnx` that level crashes onnxruntime 1.32 with a segmentation fault while the session is being created, before any audio exists. `narrate.py` builds the session itself at `ORT_ENABLE_EXTENDED`, which loads and synthesises normally. `KOKORO_ORT_OPT=none|basic|extended|all` overrides the level, `KOKORO_THREADS` the thread count (default: up to 4).
- **Voice format.** The Hugging Face voice files are raw float32 arrays (510 × 1 × 256). kokoro-onnx expects a NumPy archive keyed by voice name, so `narrate.py` writes `voices/bm_george.<digest>.npz` next to the `.bin` on first use, where `<digest>` is the start of the raw file's SHA-256, so a replaced or truncated `.bin` never reuses an old archive. It checks the raw file is exactly 522,240 bytes before any cache lookup and that the archive holds one float32 array of that shape under the voice name, rebuilding it otherwise, and writes it through a unique temporary file and an atomic rename.
- **Crash isolation.** Everything native (importing kokoro-onnx, onnxruntime, soundfile and NumPy, building the voice archive, loading the model, synthesis) runs in a child process; the parent uses the standard library only. A segfault at any of those stages is reported as `Kokoro narration crashed in native code (SIGSEGV) while <stage>` with the fallback advice, and no partial WAV is left behind.

If narration still fails on your machine, it is optional: the examples render silently with on-screen captions. You can also record the line yourself and mix the WAV under the bed.
