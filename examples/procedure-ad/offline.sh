#!/usr/bin/env bash
# Opt in to the offline Node guard (scripts/kit-env.sh). Not used by render.sh unless you ask.
export KIT_OFFLINE=1
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/env.sh"
