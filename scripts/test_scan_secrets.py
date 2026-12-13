"""Regression tests for scripts/scan_secrets.py.

Run: .venv/bin/python scripts/test_scan_secrets.py   (standard library only)

Every positive fixture string is assembled from pieces so this file passes
the scan it tests.
"""
import hashlib
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan_secrets  # noqa: E402

try:
    import PIL  # noqa: F401
    _HAVE_PIL = True
except ImportError:
    _HAVE_PIL = False

AT = "@"
EMAIL = "someone" + AT + "example.org"
HOME = "/" + "home" + "/alice/project"
TOKEN = "hf" + "_" + "A" * 34
CANARY = "zzcanary"  # hashed into a test-only denylist


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t" + AT + "t.invalid",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t" + AT + "t.invalid"})


def jpeg_with_comment(text: bytes) -> bytes:
    com = b"\xff\xfe" + struct.pack(">H", len(text) + 2) + text
    sos = b"\xff\xda" + struct.pack(">H", 8) + b"\x01\x01\x00\x00\x3f\x00"
    return b"\xff\xd8" + com + sos + b"\x00" * 16 + b"\xff\xd9"


def exif_block(tags, order=b"II") -> bytes:
    """A real TIFF/EXIF block: IFD0 with the given (tag, type, value) entries."""
    bo = "<" if order == b"II" else ">"
    head = order + (b"*\0" if order == b"II" else b"\0*") + struct.pack(bo + "I", 8)
    n = len(tags)
    data_off = 8 + 2 + 12 * n + 4
    entries, blob = b"", b""
    for tag, typ, value in tags:
        count = len(value) if typ != 2 else len(value)
        if len(value) <= 4:
            field = value.ljust(4, b"\0")
        else:
            field = struct.pack(bo + "I", data_off + len(blob))
            blob += value + (b"\0" if len(value) & 1 else b"")
        entries += struct.pack(bo + "HHI", tag, typ, count) + field
    return b"Exif\0\0" + head + struct.pack(bo + "H", n) + entries + struct.pack(bo + "I", 0) + blob


def jpeg_with_segments(*segments) -> bytes:
    """segments: (marker, payload) pairs inserted after SOI."""
    body = b"".join(b"\xff" + bytes([m]) + struct.pack(">H", len(pl) + 2) + pl for m, pl in segments)
    sos = b"\xff\xda" + struct.pack(">H", 8) + b"\x01\x01\x00\x00\x3f\x00"
    return b"\xff\xd8" + body + sos + b"\x00" * 16 + b"\xff\xd9"


def png_with_text(key: bytes, text: bytes, compressed=False) -> bytes:
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    ihdr = chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
    idat = chunk(b"IDAT", zlib.compress(b"\x00\x00"))
    if compressed:
        meta = chunk(b"zTXt", key + b"\0\0" + zlib.compress(text))
    else:
        meta = chunk(b"tEXt", key + b"\0" + text)
    return b"\x89PNG\r\n\x1a\n" + ihdr + meta + idat + chunk(b"IEND", b"")


def mp4_with_tag(text: bytes) -> bytes:
    def box(kind, body):
        return struct.pack(">I", 8 + len(body)) + kind + body
    ftyp = box(b"ftyp", b"isom\0\0\0\0isom")
    moov = box(b"moov", box(b"udta", box(b"\xa9cmt", text)))
    mdat = box(b"mdat", (EMAIL.encode() + b" ") * 3)  # sample data is not metadata
    return ftyp + moov + mdat


class ScanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q")
        (self.root / ".gitignore").write_text("ignored/\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data, track=True):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode())
        if track:
            git(self.root, "add", "-f", rel)
        return path

    def scan(self, denied=None):
        return scan_secrets.scan(self.root, denied=denied)

    # --- negatives -------------------------------------------------------
    def test_clean_tree_passes(self):
        self.write("README.md", "See https://example.com/home/docs and https://x.org/Users/guide.\n")
        self.write("media/clean.jpg", jpeg_with_comment(b"Lavf61"))
        self.write("media/clean.png", png_with_text(b"Software", b"pillow"))
        self.write("media/clean.mp4", mp4_with_tag(b"made with ffmpeg"))
        self.assertEqual(self.scan(), [])

    def test_ignored_files_are_not_scanned(self):
        self.write("ignored/notes.txt", EMAIL, track=False)
        self.assertEqual(self.scan(), [])

    def test_email_inside_mp4_sample_data_is_not_metadata(self):
        self.write("m.mp4", mp4_with_tag(b"clean"))
        self.assertEqual(self.scan(), [])

    # --- positives -------------------------------------------------------
    def test_tracked_file_in_models_folder_is_scanned(self):
        self.write("models/config.txt", "token " + TOKEN)
        self.assertIn("models/config.txt: Hugging Face token", self.scan())

    def test_untracked_unignored_file_is_scanned(self):
        self.write("notes.md", "mail " + EMAIL, track=False)
        self.assertIn("notes.md: email", self.scan())

    def test_home_path_in_filesystem_context(self):
        self.write("a.sh", f'OUT="{HOME}/out"\n')
        self.write("b.md", f"file://{HOME}\n")
        hits = self.scan()
        self.assertIn("a.sh: home path", hits)
        self.assertIn("b.md: home path", hits)

    def test_jpeg_comment(self):
        self.write("still.jpg", jpeg_with_comment(b"by " + EMAIL.encode()))
        self.assertIn("still.jpg [metadata]: email", self.scan())

    def test_jpeg_exif_xpcomment_utf16(self):
        xp = (EMAIL + "\0").encode("utf-16-le")
        exif = exif_block([(0x010F, 2, b"Cam\0"), (0x9C9C, 1, xp)])
        # An odd-length APP0 first, so a whole-file UTF-16 decode is misaligned.
        app0 = b"JFIF\0\1\1\0\0\1\0\1\0\0x"
        self.write("xp.jpg", jpeg_with_segments((0xE0, app0), (0xE1, exif)))
        self.assertIn("xp.jpg [metadata]: email", self.scan())

    def test_jpeg_exif_big_endian_user_comment(self):
        uc = b"UNICODE\0" + EMAIL.encode("utf-16-be")
        exif = exif_block([(0x9286, 7, uc)], order=b"MM")
        self.write("uc.jpg", jpeg_with_segments((0xE1, exif)))
        self.assertIn("uc.jpg [metadata]: email", self.scan())

    @unittest.skipUnless(_HAVE_PIL, "Pillow not installed")
    def test_pillow_written_xpcomment(self):
        from PIL import Image
        import io
        for prefix in (b"", b"x"):  # vary alignment of the APP1 segment
            img = Image.new("RGB", (8, 8))
            exif = Image.Exif()
            exif[0x010E] = "plain" + prefix.decode()
            exif[0x9C9C] = (EMAIL + "\0").encode("utf-16-le")
            buf = io.BytesIO()
            img.save(buf, "JPEG", exif=exif.tobytes())
            name = f"pil{len(prefix)}.jpg"
            self.write(name, buf.getvalue())
            self.assertIn(f"{name} [metadata]: email", self.scan())

    def test_corrupt_exif_fails(self):
        exif = exif_block([(0x9C9C, 1, ("x" * 20).encode("utf-16-le"))])[:-30]
        self.write("bad.jpg", jpeg_with_segments((0xE1, exif)))
        self.assertTrue(any(h.startswith("bad.jpg: unreadable metadata") for h in self.scan()))

    def test_reviewed_font_digest_passes(self):
        repo = Path(__file__).resolve().parent.parent
        font = (repo / "examples/procedure-ad/film/plex.woff2").read_bytes()
        self.write("f/plex.woff2", font)
        self.assertEqual(self.scan(), [])

    def test_unknown_font_fails(self):
        self.write("f/fake.woff2", "wOF2 contact " + EMAIL)
        self.write("f/other.ttf", b"\0\1\0\0" + b"\0" * 40)
        hits = self.scan()
        self.assertTrue(any(h.startswith("f/fake.woff2: unreviewed font") for h in hits))
        self.assertTrue(any(h.startswith("f/other.ttf: unreviewed font") for h in hits))

    def test_png_text_chunks(self):
        self.write("a.png", png_with_text(b"Source", HOME.encode()))
        self.write("b.png", png_with_text(b"Comment", TOKEN.encode(), compressed=True))
        hits = self.scan()
        self.assertIn("a.png [metadata]: home path", hits)
        self.assertIn("b.png [metadata]: Hugging Face token", hits)

    def test_mp4_tags(self):
        self.write("clip.mp4", mp4_with_tag(EMAIL.encode()))
        self.assertIn("clip.mp4 [metadata]: email", self.scan())

    def test_filename(self):
        self.write(f"docs/{EMAIL}.txt", "fine")
        self.assertIn(f"docs/{EMAIL}.txt [filename]: email", self.scan())

    def test_symlink_target(self):
        os.symlink(HOME + "/secret", self.root / "link")
        git(self.root, "add", "link")
        self.assertIn("link [symlink target]: home path", self.scan())

    def test_staged_blob_differs_from_worktree(self):
        path = self.write("c.txt", "contact " + EMAIL)
        path.write_text("clean now")
        self.assertIn("c.txt [staged]: email", self.scan())

    def test_unknown_binary_fails(self):
        self.write("weights.onnx", b"\0\1\2" * 10)
        self.assertTrue(any("unscanned binary" in h for h in self.scan()))

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can read anything")
    def test_unreadable_candidate_fails(self):
        path = self.write("locked.txt", "fine")
        path.chmod(0)
        try:
            self.assertTrue(any(h.startswith("locked.txt: unreadable") for h in self.scan()))
        finally:
            path.chmod(0o644)

    def test_hashed_denylist(self):
        denied = {hashlib.sha256(CANARY.encode()).hexdigest()}
        self.write("d.md", f"Shot on a {CANARY.upper()} unit.")
        self.assertIn("d.md: denylist", self.scan(denied=denied))

    def test_real_repo_passes(self):
        repo = Path(__file__).resolve().parent.parent
        self.assertEqual(scan_secrets.scan(repo), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
