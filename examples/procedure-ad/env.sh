#!/usr/bin/env bash
# Local render environment. Paths stay inside the kit.
#   KIT_OFFLINE=1   refuse non-local Node sockets and npm registry access
#   KIT_SANDBOX=1   put HOME and caches under .runtime
#   CHROME_BIN      Chrome or Chromium executable
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/../../scripts/kit-env.sh" "$HERE"
