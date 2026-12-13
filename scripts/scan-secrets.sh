#!/usr/bin/env bash
# Scan everything that would ship (tracked, staged and non-ignored untracked
# files, their names, symlink targets and image/video metadata) for emails,
# home-directory paths, credential shapes and a hashed denylist of names.
# The logic lives in scan_secrets.py; scripts/test_scan_secrets.py covers it.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec python3 "$ROOT/scripts/scan_secrets.py" "$ROOT"
