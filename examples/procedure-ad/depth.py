"""Depth Anything V2 Small on the four stills the procedure ad uses.

Expects 1530x2720 PNGs in the cinematic stills directory. The kit ships
765x1360 JPEGs; this script upscales those in memory when the PNG is absent
and prints a note. For files on disk, run scripts/upscale-stills.py.
"""
from pathlib import Path
import os, sys
import numpy as np
from PIL import Image, ImageFilter
import onnxruntime as rt

HERE = Path(__file__).resolve().parent
STILLS = Path(os.environ.get("STILLS_DIR", HERE.parent / "cinematic-stills" / "stills"))
EXPECTED = (1530, 2720)
MODEL_CANDIDATES = [
    HERE / "models" / "depth.onnx",
    HERE.parents[1] / "models" / "depth-anything-v2-small.onnx",
]

def model_path():
    for path in MODEL_CANDIDATES:
        if path.is_file() and path.stat().st_size > 0:
            return path
    sys.exit(
        "Missing Depth Anything V2 Small weights.\n"
        "Run: bash scripts/download-models.sh\n"
        "Source: https://huggingface.co/onnx-community/depth-anything-v2-small"
    )

def load_still(index):
    pngs = sorted(STILLS.glob(f"S{index:02d}_*.png"))
    jpgs = sorted(STILLS.glob(f"S{index:02d}_*.jpg"))
    if pngs:
        im = Image.open(pngs[0]).convert("RGB")
        if im.size != EXPECTED:
            print(f"note: {pngs[0].name} is {im.size[0]}x{im.size[1]}; expected {EXPECTED[0]}x{EXPECTED[1]}. Resampling.")
            im = im.resize(EXPECTED, Image.Resampling.LANCZOS)
        return pngs[0], im
    if jpgs:
        im = Image.open(jpgs[0]).convert("RGB")
        print(
            f"note: {jpgs[0].name} is a {im.size[0]}x{im.size[1]} JPEG. "
            f"The render expects a {EXPECTED[0]}x{EXPECTED[1]} PNG. Upscaling in memory. "
            "Run python3 scripts/upscale-stills.py to write the PNG."
        )
        return jpgs[0], im.resize(EXPECTED, Image.Resampling.LANCZOS)
    sys.exit(f"Missing still S{index:02d} in {STILLS}")

def main():
    opt = rt.SessionOptions()
    opt.intra_op_num_threads = int(os.environ.get("DEPTH_THREADS", "4"))
    session = rt.InferenceSession(str(model_path()), sess_options=opt, providers=["CPUExecutionProvider"])
    film = HERE / "film"
    film.mkdir(exist_ok=True)
    for index in (1, 5, 11, 10):
        source, im = load_still(index)
        im.resize((1350, 2400), Image.Resampling.LANCZOS).save(film / f"s{index}.jpg", quality=97, subsampling=0)
        x = (np.array(im.resize((392, 700))) / 255.0 - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        depth = session.run(None, {"pixel_values": x.transpose(2, 0, 1)[None].astype("float32")})[0][0]
        low, high = np.percentile(depth, [0.5, 99.5])
        blur = 10.8 if index == 11 else 5.8
        plate = Image.fromarray(np.uint8(255 * np.clip((depth - low) / (high - low), 0, 1)))
        plate.filter(ImageFilter.GaussianBlur(blur)).save(film / f"d{index}.png")
        print(source, float(low), float(high))

if __name__ == "__main__":
    main()
