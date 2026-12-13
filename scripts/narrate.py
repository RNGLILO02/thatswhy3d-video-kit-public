#!/usr/bin/env python3
"""Local narration with Kokoro-82M. Weights are downloaded, not committed.

  bash scripts/download-models.sh --kokoro
  .venv/bin/pip install -r requirements-tts.txt
  npm run narrate -- "A short line of narration." out/line.wav
  (same as: .venv/bin/python scripts/narrate.py "..." out/line.wav)

Narration is optional. The procedure ad does not use it. kokoro-onnx 0.6.1
supports Python 3.10 to 3.13 (it rejects 3.14); the tested setup is 3.13.

What this script does on purpose:

* The onnxruntime session is built here, with graph optimisation capped at
  ORT_ENABLE_EXTENDED. With ORT_ENABLE_ALL (the onnxruntime default, and what
  kokoro-onnx uses), onnxruntime 1.32 on x86-64 CPU segfaults while optimising
  the onnx-community model_q8f16.onnx graph, before any audio is produced.
  Set KOKORO_ORT_OPT=all to try the default again, or none to disable
  optimisation entirely.
* The Hugging Face voice files (voices/<name>.bin) are raw float32 arrays of
  shape (510, 1, 256). kokoro-onnx expects a NumPy archive keyed by voice
  name, so the raw file is wrapped in voices/<name>.<digest>.npz, where
  <digest> is the start of the raw file's SHA-256: a replaced or truncated
  .bin never reuses an old archive. The raw byte count is checked before
  any cache lookup, the archive is validated (key, shape, dtype) and written
  through a unique temporary file and an atomic rename, so concurrent runs
  cannot read a half-written cache.
* Everything native runs in a child process: importing kokoro_onnx,
  onnxruntime, soundfile and NumPy, building the voice archive, creating the
  session and synthesising. The parent uses the standard library only, so a
  native crash at any of those stages (a segfault cannot be caught in Python)
  is reported as a failed worker with the stage it reached and the fallback
  advice. Cache, output-folder and WAV errors take the same path. The WAV
  appears at its destination only when it is complete.

If narration still fails on your machine, render without it: the captions are
timed on their own and every example builds silently.
"""
from pathlib import Path
import hashlib
import os
import signal
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
KOKORO_DIR = ROOT / "models" / "kokoro"
MODEL = Path(os.environ.get("KOKORO_MODEL", KOKORO_DIR / "model_q8f16.onnx"))
VOICE_NAME = os.environ.get("KOKORO_VOICE", "bm_george")
VOICE = KOKORO_DIR / "voices" / f"{VOICE_NAME}.bin"
VOICE_SHAPE = (510, 1, 256)
VOICE_BYTES = 510 * 1 * 256 * 4  # float32
OPT_LEVELS = ("none", "basic", "extended", "all")
STAGE = "@stage "  # worker progress lines on stderr

FALLBACK = (
    "Narration is optional. Without it, keep the captions on screen and render "
    "silently, or record the line yourself and pass the WAV to the mix."
)


def fail(message: str, code: int = 1):
    print(f"{message}\n{FALLBACK}", file=sys.stderr)
    sys.exit(code)


def bad_voice_size(path: Path, size: int) -> str:
    return (f"{path} is {size} bytes; a Kokoro voice is {VOICE_BYTES} bytes "
            f"(float32 {VOICE_SHAPE}). Delete it and run: bash scripts/download-models.sh --kokoro")


# --- worker side: the only code that touches native libraries ---------------

class WorkerError(Exception):
    pass


def stage(name: str) -> None:
    print(STAGE + name, file=sys.stderr, flush=True)


def valid_archive(npz: Path, key: str) -> bool:
    import numpy as np

    try:
        with np.load(npz, allow_pickle=False) as data:
            if list(data.files) != [key]:
                return False
            arr = data[key]
            return arr.shape == VOICE_SHAPE and arr.dtype == np.float32
    except Exception:  # noqa: BLE001 - any unreadable cache is rebuilt
        return False


def voices_archive(raw_path: Path) -> Path:
    """Wrap a raw Hugging Face voice .bin in the .npz layout kokoro-onnx loads.
    The archive name carries the raw file's digest, so it is only reused for
    exactly the bytes it was built from."""
    import numpy as np

    key = raw_path.stem
    try:
        raw_bytes = raw_path.read_bytes()
    except OSError as error:
        raise WorkerError(f"Cannot read {raw_path}: {error.strerror or error}")
    if len(raw_bytes) != VOICE_BYTES:
        raise WorkerError(bad_voice_size(raw_path, len(raw_bytes)))
    digest = hashlib.sha256(raw_bytes).hexdigest()[:16]
    npz = raw_path.with_name(f"{key}.{digest}.npz")
    if npz.is_file() and valid_archive(npz, key):
        return npz
    raw = np.frombuffer(raw_bytes, dtype=np.float32).reshape(VOICE_SHAPE)
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=f".{key}.", suffix=".partial.npz", dir=npz.parent)
        with os.fdopen(fd, "wb") as fh:
            np.savez(fh, **{key: raw})
        if not valid_archive(Path(tmp), key):
            raise WorkerError(f"Could not write a valid voice archive at {npz}.")
        os.replace(tmp, npz)
    except OSError as error:
        raise WorkerError(f"Cannot write the voice cache {npz}: {error.strerror or error}")
    finally:
        if tmp and os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
    return npz


def session(model_path: Path, level: str, threads: int):
    import onnxruntime as rt

    levels = {
        "none": rt.GraphOptimizationLevel.ORT_DISABLE_ALL,
        "basic": rt.GraphOptimizationLevel.ORT_ENABLE_BASIC,
        "extended": rt.GraphOptimizationLevel.ORT_ENABLE_EXTENDED,
        "all": rt.GraphOptimizationLevel.ORT_ENABLE_ALL,
    }
    opts = rt.SessionOptions()
    opts.graph_optimization_level = levels[level]
    opts.intra_op_num_threads = threads
    opts.inter_op_num_threads = 1
    return rt.InferenceSession(str(model_path), opts, providers=["CPUExecutionProvider"])


def worker(text: str, wav: str, level: str, threads: str) -> None:
    """Child process: import, build the voice archive, synthesise, write the WAV.
    May die from a native crash; the parent reports that."""
    try:
        stage("importing narration libraries")
        try:
            import numpy  # noqa: F401
            from kokoro_onnx import Kokoro
            import soundfile as sf
        except ImportError as error:
            raise WorkerError(f"Narration extras are not installed in {sys.executable} ({error.name}).\n"
                              "Install them: .venv/bin/pip install -r requirements-tts.txt")
        stage("preparing the voice archive")
        archive = voices_archive(VOICE)
        stage("loading the Kokoro model")
        kokoro = Kokoro.from_session(session(MODEL, level, int(threads)), str(archive))
        stage("synthesising")
        samples, rate = kokoro.create(text, voice=VOICE_NAME, speed=1.0, lang="en-gb")
        stage("writing the WAV")
        sf.write(wav, samples, rate, format="WAV")
    except WorkerError as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
    except Exception as error:  # noqa: BLE001 - report and point at the fallback
        print(f"Kokoro narration failed: {type(error).__name__}: {error}", file=sys.stderr)
        sys.exit(2)
    print(f"{len(samples) / rate:.2f} s at {rate} Hz")


# --- parent side: standard library only -------------------------------------

def check_environment() -> tuple[str, int]:
    if not ((3, 10) <= sys.version_info[:2] <= (3, 13)):
        fail(f"Narration needs Python 3.10-3.13 (kokoro-onnx 0.6.1); this is {sys.version.split()[0]}. "
             "Recreate .venv with python3.13 or python3.12, then run: "
             ".venv/bin/pip install -r requirements.txt -r requirements-tts.txt")
    if not MODEL.is_file() or not VOICE.is_file():
        fail("Missing Kokoro weights. Run: bash scripts/download-models.sh --kokoro")
    try:
        size = VOICE.stat().st_size
    except OSError as error:
        fail(f"Cannot read {VOICE}: {error.strerror or error}")
    if size != VOICE_BYTES:
        fail(bad_voice_size(VOICE, size))
    level = os.environ.get("KOKORO_ORT_OPT", "extended").lower()
    if level not in OPT_LEVELS:
        fail(f"KOKORO_ORT_OPT must be one of {', '.join(OPT_LEVELS)}, not {level!r}.")
    raw_threads = os.environ.get("KOKORO_THREADS") or str(min(4, os.cpu_count() or 1))
    try:
        threads = max(1, int(raw_threads))
    except ValueError:
        fail(f"KOKORO_THREADS must be a whole number, not {raw_threads!r}.")
    return level, threads


def split_stderr(stderr: str) -> tuple[str, list[str]]:
    """Last stage the worker reached, and its other stderr lines."""
    last, other = "starting", []
    for line in stderr.splitlines():
        if line.startswith(STAGE):
            last = line[len(STAGE):]
        elif line.strip():
            other.append(line)
    return last, other


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--worker":
        worker(*sys.argv[2:6])
        return
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        sys.exit('usage: npm run narrate -- "text" [out.wav]\n'
                 '   or: .venv/bin/python scripts/narrate.py "text" [out.wav]')
    text = sys.argv[1]
    dest = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "out" / "narration.wav").resolve()
    level, threads = check_environment()
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=f".{dest.stem}.", suffix=".partial.wav", dir=dest.parent)
        os.close(fd)
    except OSError as error:
        fail(f"Cannot write to {dest.parent}: {error.strerror or error}")
    try:
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--worker", text, tmp, level, str(threads)],
            capture_output=True, text=True,
        )
        reached, errors = split_stderr(proc.stderr)
        if proc.returncode < 0:
            try:
                name = signal.Signals(-proc.returncode).name
            except ValueError:
                name = f"signal {-proc.returncode}"
            detail = errors[-1:] or [""]
            fail(f"Kokoro narration crashed in native code ({name}) while {reached}. "
                 f"Try KOKORO_ORT_OPT=none. {detail[0]}".rstrip())
        if proc.returncode != 0:
            fail("\n".join(errors) or f"Kokoro narration worker exited with code {proc.returncode} while {reached}.")
        if os.path.getsize(tmp) <= 44:
            fail("Kokoro produced no audio.")
        os.replace(tmp, dest)
    except OSError as error:
        fail(f"Could not write {dest}: {error.strerror or error}")
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    print(f"Wrote {dest}: {proc.stdout.strip()}, voice {VOICE_NAME}")


if __name__ == "__main__":
    main()
