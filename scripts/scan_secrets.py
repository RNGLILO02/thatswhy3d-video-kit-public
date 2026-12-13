#!/usr/bin/env python3
"""Scan everything that would ship for personal data and credentials.

Inside a git checkout the candidates are every tracked file (whatever folder it
is in), every untracked file that .gitignore does not exclude, and the staged
blob of every path with staged changes. Outside a checkout every file under the
root is scanned except dependency and output folders.

Checked for each candidate:
  * the path itself and, for symlinks, the link target;
  * text files in full;
  * JPEG, PNG, MP4/MOV and RIFF (WAV/WebP) files: their metadata segments only
    (APPn/COM, ancillary PNG chunks, every MP4 box except mdat, RIFF chunks
    except the sample/bitstream data);
  * EXIF blocks (JPEG APP1, PNG eXIf, WebP EXIF) are parsed and every text-like
    tag value is decoded on its own (ASCII, UTF-16LE XP* tags, UserComment);
  * fonts are allowlisted only by SHA-256 of the reviewed upstream copies; a
    font with any other digest fails until it is reviewed and added;
  * any other binary fails with "unscanned binary" so nothing ships unseen.

A candidate that cannot be read fails the scan.

Patterns: email addresses, home-directory paths in a filesystem context (not
inside an http(s) URL), common credential shapes, and a hashed denylist of
names that must not ship with this kit. Everything is standard library only.
"""
from __future__ import annotations

import hashlib
import os
import re
import struct
import subprocess
import sys
import zlib
from pathlib import Path

DENIED = {
    "f35ffa0f03a1ba9e2fbe8321d135c8eebe0f3afaa5e891e5cda2b369940a35ad",
    "96d8be01859177c3a4361a1d5eb7433a7924fa175dae374510f00aacacb9dd79",
    "201a10528b41da42e9c904f2895f7c4d6fb2e41338de588acf4b4d814007ef87",
    "37b587ba27ac5685185990cc07886b9aff16b847ea5e878334afd599a4583712",
    "6b99b07fc0272be266c699b5a9b402086e1deca574ae43ee4410eee9eb446ac9",
    "a33a3d4c2e3930c832fa8403f34a68e2bcf01592087719650135294e7410f3a0",
    "9d35b5e443266e2fa85f835d9ed85a5415fa02e9cef7c5b7e494ce72bf702fa6",
    "c6216a1681170b6dc7a4609046ef7dea8eb40cc6fbb16420a4c0ddf916e5575a",
    "0caff2ac7ab212c9ad35ec354cd00485b944796f8834cb1e9b402cf91e42500b",
    "a96cea295d8a4d73648ea03a024825e6820cccbe8f5900b6a6e1c824a6fe64a7",
    "eb8a7495345919788d9a359150ce1329d7ad8c46e946b071050e3d7d0d1a1a34",
    "ecf8d51497c355c456aaab287e0569d3808df8a25749beaceb8b1ab8fc1d8e30",
    "9cc758f302b24bff5e1859e6dd8dab282ee54639d7e9682c0b2140bb354ecfb0",
    "e5dc51d96d52399ae2d1a224d00fdbb917db0886ee4dcabae86058d21020ee38",
    "0a10917a043d416b6a7ae884d709344a3acb83d19900c7650fe212df755fe467",
    "9eb495cca9e661908ef4bf7061be740910adc6d7b530ec547ae6efd932a6dea7",
    "3c790b33540f369b2bbe4369b42328afa6b18f041f1409fe39066546a6c09550",
    "5b51169ee3f685a25aaec16c9255f815254b55df166691b83d9a8c8128e2ef7b",
    "73ae9bf61df2be4e353942e40907c538bc6956d7c8bdca9fef55dff43653352a",
}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
WORD = re.compile(r"[a-z0-9@.+_-]+")
# A home directory in a filesystem context: at the start, after whitespace,
# quotes, brackets, '=' or ':' (PATH lists), or after file://. A /home/ segment
# inside an http(s) URL is preceded by a host or path character and is skipped.
# Built from pieces so this file does not match itself.
_HOME = "(?:" + "/" + "home" + "|" + "/" + "Users" + "|" + "/" + "root" + ")"
HOME_PATH = re.compile(
    r"(?:(?<=file://)|(?<![\w.~/%+-]))" + _HOME + r"/[\w.-]+"
    + r"|" + r"\b[A-Za-z]:\\" + "Users" + r"\\[\w.-]+"
    + r"|" + "~/" + r"\.agents\b"
)
SECRETS = {
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})",
    "OpenAI/Anthropic-style key": r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}",
    "Hugging Face token": r"\bhf_[A-Za-z0-9]{30,}",
    "AWS access key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}",
    "Slack token": r"\bxox[abposr]-[A-Za-z0-9-]{10,}",
    "Stripe key": r"\b[rs]k_live_[A-Za-z0-9]{20,}",
    "npm token": r"\bnpm_[A-Za-z0-9]{36}\b",
    "private key": r"-----BEGIN [A-Z ]*" + "PRIVATE KEY-----",
    "JWT": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "URL with credentials": r"[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@",
}
SECRETS = {name: re.compile(p) for name, p in SECRETS.items()}

# Only used outside a git checkout, where .gitignore cannot decide.
FALLBACK_SKIP_DIRS = {".git", "node_modules", ".venv", ".runtime", "out", "__pycache__"}
FALLBACK_SKIP_SUFFIX = {".onnx", ".npz", ".bin", ".pyc"}
FONT_SUFFIXES = {".woff2", ".woff", ".ttf", ".otf"}
# Reviewed upstream Fontsource WOFF2 files (OFL-1.1, see CREDITS.md):
REVIEWED_FONTS = {
    "8c2def024c1bf31aacf3624ae3c4d701269b4ec3dc765c04830839f0d36b2d9e",  # Manrope
    "6e618344335cc436ffd25deba4f4cb5a60ca6c3a4832e67f236ca43922f74eea",  # IBM Plex
}


class Unscannable(Exception):
    pass


def check_text(text: str, where: str, denied: set[str]) -> list[str]:
    hits = []
    if EMAIL.search(text):
        hits.append(f"{where}: email")
    if HOME_PATH.search(text):
        hits.append(f"{where}: home path")
    for name, pattern in SECRETS.items():
        if pattern.search(text):
            hits.append(f"{where}: {name}")
    words = WORD.findall(text.lower())
    grams = set(words)
    grams.update(f"{a} {b}" for a, b in zip(words, words[1:]))
    if any(hashlib.sha256(g.encode()).hexdigest() in denied for g in grams):
        hits.append(f"{where}: denylist")
    return hits


def _decode_all(segments: list[bytes]) -> str:
    """Decode each metadata segment on its own, so one segment's length cannot
    shift the UTF-16 alignment of the next. Latin-1 keeps every byte; UTF-16
    at both alignments and both byte orders catches wide-character tags; EXIF
    blocks are additionally parsed tag by tag."""
    parts = []
    for seg in segments:
        parts.append(seg.decode("latin-1"))
        for off in (0, 1):
            parts.append(seg[off:].decode("utf-16-le", "ignore"))
            parts.append(seg[off:].decode("utf-16-be", "ignore"))
        parts.extend(exif_text(seg))
    return "\n".join(parts)


_XP_TAGS = {0x9C9B, 0x9C9C, 0x9C9D, 0x9C9E, 0x9C9F}  # XPTitle..XPSubject
_SUB_IFDS = {0x8769, 0x8825, 0xA005}  # Exif, GPS, Interop
_TYPE_SIZE = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8}


def exif_text(seg: bytes) -> list[str]:
    """Return every BYTE/ASCII/UNDEFINED tag value of an EXIF/TIFF block, decoded."""
    if seg.startswith(b"Exif\0\0"):
        tiff = seg[6:]
    elif seg[:4] in (b"II*\0", b"MM\0*"):
        tiff = seg
    else:
        return []
    if len(tiff) < 8:
        raise Unscannable("truncated EXIF header")
    bo = "<" if tiff[:2] == b"II" else ">"
    if tiff[:2] not in (b"II", b"MM"):
        raise Unscannable("bad EXIF byte order")
    out: list[str] = []
    todo = [struct.unpack(bo + "I", tiff[4:8])[0]]
    seen: set[int] = set()
    while todo:
        off = todo.pop()
        if off == 0 or off in seen:
            continue
        seen.add(off)
        if len(seen) > 64 or off + 2 > len(tiff):
            raise Unscannable("corrupt EXIF IFD chain")
        (count,) = struct.unpack(bo + "H", tiff[off:off + 2])
        end = off + 2 + 12 * count
        if end + 4 > len(tiff):
            raise Unscannable("truncated EXIF IFD")
        for k in range(count):
            e = off + 2 + 12 * k
            tag, typ, n = struct.unpack(bo + "HHI", tiff[e:e + 8])
            size = _TYPE_SIZE.get(typ, 1) * n
            if tag in _SUB_IFDS:
                todo.append(struct.unpack(bo + "I", tiff[e + 8:e + 12])[0])
                continue
            if typ not in (1, 2, 7):
                continue
            if size <= 4:
                val = tiff[e + 8:e + 8 + size]
            else:
                (voff,) = struct.unpack(bo + "I", tiff[e + 8:e + 12])
                if voff + size > len(tiff):
                    raise Unscannable("EXIF value out of range")
                val = tiff[voff:voff + size]
            if tag in _XP_TAGS:
                out.append(val.decode("utf-16-le", "replace"))
            elif tag == 0x9286 and len(val) >= 8:  # UserComment: 8-byte charset id
                body = val[8:]
                out += [body.decode("latin-1"), body.decode("utf-16-le", "replace"),
                        body.decode("utf-16-be", "replace")]
            else:
                out.append(val.decode("latin-1"))
                out.append(val.decode("utf-16-le", "replace"))
        todo.append(struct.unpack(bo + "I", tiff[end:end + 4])[0])
    return out


def jpeg_metadata(data: bytes) -> bytes:
    if data[:2] != b"\xff\xd8":
        raise Unscannable("not a JPEG")
    out, i = [], 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            raise Unscannable("corrupt JPEG marker stream")
        marker = data[i + 1]
        if marker == 0xFF:
            i += 1
            continue
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        if marker == 0xD9:
            break
        (length,) = struct.unpack(">H", data[i + 2:i + 4])
        seg = data[i + 4:i + 2 + length]
        if 0xE0 <= marker <= 0xEF or marker == 0xFE:
            out.append(seg)
        if marker == 0xDA:  # start of scan: entropy-coded data follows
            break
        i += 2 + length
    # Anything after EOI (some tools append data) is scanned too.
    end = data.rfind(b"\xff\xd9")
    if end != -1 and end + 2 < len(data):
        out.append(data[end + 2:])
    return out


def png_metadata(data: bytes) -> bytes:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Unscannable("not a PNG")
    out, i = [], 8
    image_chunks = {b"IHDR", b"PLTE", b"IDAT", b"IEND"}
    while i + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[i:i + 8])
        body = data[i + 8:i + 8 + length]
        if kind == b"eXIf":
            out.append(body)
        elif kind not in image_chunks:
            out.append(kind + b" " + body)
            try:
                if kind == b"zTXt":
                    key, _, rest = body.partition(b"\0")
                    out.append(zlib.decompress(rest[1:]))
                elif kind == b"iTXt":
                    key, _, rest = body.partition(b"\0")
                    if rest[:1] == b"\1":
                        text = rest[2:].split(b"\0", 2)[-1]
                        out.append(zlib.decompress(text))
            except zlib.error as exc:
                raise Unscannable(f"corrupt compressed PNG text chunk: {exc}")
        i += 12 + length
        if kind == b"IEND":
            break
    if i < len(data):
        out.append(data[i:])
    return out


def mp4_metadata(data: bytes) -> bytes:
    out, i = [], 0
    while i + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[i:i + 8])
        header = 8
        if size == 1:
            (size,) = struct.unpack(">Q", data[i + 8:i + 16])
            header = 16
        elif size == 0:
            size = len(data) - i
        if size < header:
            raise Unscannable("corrupt MP4 box")
        if kind != b"mdat":
            out.append(data[i:i + size])
        i += size
    if i == 0:
        raise Unscannable("not an MP4")
    return out


def riff_metadata(data: bytes) -> bytes:
    if data[:4] != b"RIFF":
        raise Unscannable("not a RIFF file")
    out, i = [], 12
    payload = {b"data", b"VP8 ", b"VP8L", b"ANMF", b"ALPH"}
    while i + 8 <= len(data):
        kind, size = struct.unpack("<4sI", data[i:i + 8])
        if kind == b"EXIF":
            out.append(data[i + 8:i + 8 + size])
        elif kind not in payload:
            out.append(kind + b" " + data[i + 8:i + 8 + size])
        i += 8 + size + (size & 1)
    return out


METADATA = {
    ".jpg": jpeg_metadata, ".jpeg": jpeg_metadata,
    ".png": png_metadata,
    ".mp4": mp4_metadata, ".mov": mp4_metadata, ".m4a": mp4_metadata,
    ".wav": riff_metadata, ".webp": riff_metadata,
}


def scan_blob(rel: str, data: bytes, denied: set[str]) -> list[str]:
    suffix = Path(rel).suffix.lower()
    if suffix in METADATA:
        try:
            text = _decode_all(METADATA[suffix](data))
        except (Unscannable, struct.error) as exc:
            return [f"{rel}: unreadable metadata ({exc})"]
        return check_text(text, f"{rel} [metadata]", denied)
    if suffix in FONT_SUFFIXES:
        if hashlib.sha256(data).hexdigest() in REVIEWED_FONTS:
            return []
        return [f"{rel}: unreviewed font (compare with upstream, then add its sha256 to REVIEWED_FONTS)"]
    if b"\0" in data[:8192]:
        return [f"{rel}: unscanned binary (add a metadata handler or ignore it)"]
    return check_text(data.decode("utf-8", "replace"), rel, denied)


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout


def candidates(root: Path):
    """Yield (relative path, on-disk path or None, staged blob or None)."""
    try:
        _git(root, "rev-parse", "--is-inside-work-tree")
    except (OSError, subprocess.CalledProcessError):
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(root)
            if any(part in FALLBACK_SKIP_DIRS for part in rel.parts):
                continue
            if path.suffix.lower() in FALLBACK_SKIP_SUFFIX:
                continue
            if path.is_file() or path.is_symlink():
                yield str(rel), path, None
        return
    listed = _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    staged = set(p for p in _git(root, "diff", "--cached", "--name-only", "-z").decode().split("\0") if p)
    seen = set()
    for rel in listed.decode().split("\0"):
        if not rel or rel in seen:
            continue
        seen.add(rel)
        path = root / rel
        blob = None
        if rel in staged:
            try:
                blob = _git(root, "cat-file", "blob", f":{rel}")
            except subprocess.CalledProcessError:
                blob = None  # staged deletion
        if not (path.exists() or path.is_symlink()):
            # Tracked but deleted from the work tree: the index copy still ships.
            if blob is None:
                try:
                    blob = _git(root, "cat-file", "blob", f":{rel}")
                except subprocess.CalledProcessError:
                    continue
            path = None
        yield rel, path, blob


def scan(root: Path, denied: set[str] | None = None) -> list[str]:
    denied = DENIED if denied is None else denied
    root = Path(root).resolve()
    hits: list[str] = []
    for rel, path, staged in candidates(root):
        hits += check_text(rel, f"{rel} [filename]", denied)
        if path is not None and path.is_symlink():
            hits += check_text(os.readlink(path), f"{rel} [symlink target]", denied)
        elif path is not None:
            if path.is_dir():
                continue  # a submodule or nested checkout listed by git
            try:
                data = path.read_bytes()
            except OSError as exc:
                hits.append(f"{rel}: unreadable ({exc.strerror or exc})")
                continue
            hits += scan_blob(rel, data, denied)
        if staged is not None:
            hits += [h.replace(rel, f"{rel} [staged]", 1) for h in scan_blob(rel, staged, denied)]
    return sorted(set(hits))


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    hits = scan(root)
    if hits:
        print("\n".join(hits))
        return 1
    print("Secret/PII scan passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
