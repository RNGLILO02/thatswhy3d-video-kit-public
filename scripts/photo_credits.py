"""Credits for locally supplied reference photographs.

No photograph ships with the kit. When you drop one into
assets/reference-photos/, put a sidecar next to it named <stem>.credit.json:

    {
      "creator": "Jane Doe",
      "source_url": "https://commons.wikimedia.org/wiki/File:Example.jpg",
      "license": "CC BY-SA 4.0",
      "license_url": "https://creativecommons.org/licenses/by-sa/4.0/"
    }

creator, source_url and license are required and must be nonblank strings;
license_url is optional. Each URL must use http or https and name a host. The builds read the license from this file only. They never infer it
from a filename or from the table in assets/reference-photos/CREDITS.md, and
they stop with a clear message when a supplied photo has no valid sidecar.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

REQUIRED = ("creator", "source_url", "license")
OPTIONAL = ("license_url",)
URL_FIELDS = ("source_url", "license_url")


class CreditError(SystemExit):
    """Raised (as a clean exit with a message) for a photo without usable credits."""


def sidecar_for(photo: Path) -> Path:
    photo = Path(photo)
    return photo.with_name(photo.stem + ".credit.json")


def load_credit(photo: Path) -> dict:
    photo = Path(photo)
    sidecar = sidecar_for(photo)
    example = (
        '{"creator": "...", "source_url": "https://...", "license": "CC BY 4.0", '
        '"license_url": "https://..."}'
    )
    if not sidecar.is_file():
        raise CreditError(
            f"{photo.name} is a supplied photograph but {sidecar.name} is missing.\n"
            f"Create {sidecar} with the creator, source URL and license from the photo's source page, e.g.\n"
            f"  {example}\n"
            "or remove the photo to render a placeholder."
        )
    try:
        data = json.loads(sidecar.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise CreditError(f"{sidecar} is not readable JSON ({exc}).")
    if not isinstance(data, dict):
        raise CreditError(f"{sidecar} must hold a JSON object like {example}")
    missing = [k for k in REQUIRED if k not in data or data[k] is None]
    if missing:
        raise CreditError(f"{sidecar} is missing {', '.join(missing)}. Required: {', '.join(REQUIRED)}.")
    credit = {}
    for key in REQUIRED + OPTIONAL:
        if key not in data or (key in OPTIONAL and data[key] in (None, "")):
            continue
        value = data[key]
        if not isinstance(value, str) or not value.strip():
            raise CreditError(f"{sidecar}: {key} must be a nonblank string, got {json.dumps(value)[:80]}.")
        if any(ch in value for ch in "\r\n\t"):
            raise CreditError(f"{sidecar}: {key} must be a single line.")
        value = value.strip()
        if key in URL_FIELDS:
            try:
                parts = urlsplit(value)
                host = parts.hostname
            except ValueError as exc:
                raise CreditError(f"{sidecar}: {key} is not a valid URL ({exc}).")
            if parts.scheme.lower() not in ("http", "https") or not host or any(c.isspace() for c in value):
                raise CreditError(f"{sidecar}: {key} must be an http(s) URL with a host name, got {value!r}.")
        credit[key] = value
    return credit


def credit_lines(credit: dict, indent: str = "    ") -> list[str]:
    lines = [f"{indent}Creator: {credit['creator']}", f"{indent}Source: {credit['source_url']}"]
    license_line = f"{indent}License: {credit['license']}"
    if credit.get("license_url"):
        license_line += f" ({credit['license_url']})"
    return lines + [license_line]
