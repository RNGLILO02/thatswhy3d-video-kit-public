#!/usr/bin/env bash
# Install Node dependencies for each example and a Python virtualenv for depth, audio and image prep.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

need() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing $1. Install it, then run this script again." >&2
    exit 1
  fi
}

need node
need npm
need python3
need ffmpeg

need curl

# HyperFrames 0.10 refuses to start below Node 22.19.0.
if ! node -e 'const [a,b]=process.versions.node.split(".").map(Number); process.exit(a>22||(a===22&&b>=19)?0:1)'; then
  echo "Node 22.19.0 or newer is required (found $(node -v))." >&2
  exit 1
fi

echo "Node $(node -v) / npm $(npm -v)"
echo "Python $(python3 --version)"
ffmpeg -version | head -n 1

if [[ ! -d .venv ]]; then
  if ! python3 -m venv .venv; then
    echo "python3 -m venv failed. Install python3-venv (for example: apt install python3-venv) and run this script again." >&2
    exit 1
  fi
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

for example in examples/procedure-ad examples/treatment-motion examples/cinematic-stills examples/treatment-explainer; do
  echo "npm ci in $example"
  (cd "$example" && npm ci)
done

mkdir -p out models
echo
echo "Setup finished."
echo "Next: bash scripts/download-models.sh"
echo "      python3 scripts/upscale-stills.py"
echo "      npm run smoke:procedure-ad"
