#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if [[ ! -x node_modules/.bin/esbuild ]]; then
  # shellcheck disable=SC1091
  source ./env.sh
  ensure_node_modules
fi
# Three.js is bundled into both outputs: prepend its full MIT notice from the
# installed package and keep upstream @license comments.
three_notice="/*! three.js (bundled) -- $(cat node_modules/three/LICENSE) */"
for entry in show plates; do
  node_modules/.bin/esbuild "src/$entry.js" --bundle --outfile="film/$entry.js" \
    --legal-comments=inline --banner:js="$three_notice" --log-level=error
done
# GSAP is not vendored. Copy the npm build unchanged, notices included.
cp node_modules/gsap/dist/gsap.min.js film/gsap.min.js
