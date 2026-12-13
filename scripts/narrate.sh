#!/usr/bin/env bash
# Run scripts/narrate.py with the kit's virtualenv, where setup installs the
# narration extras. Usage: npm run narrate -- "A short line." out/line.wav
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
if [[ ! -x "$PY" ]]; then
  echo "The kit virtualenv is missing ($PY)." >&2
  echo "Run: bash scripts/setup.sh && .venv/bin/pip install -r requirements-tts.txt" >&2
  echo "Narration is optional: every example renders silently with on-screen captions." >&2
  exit 1
fi
exec "$PY" "$ROOT/scripts/narrate.py" "$@"
