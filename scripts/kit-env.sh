#!/usr/bin/env bash
# Shared environment for every example.
# Source from an example directory:
#   source /path/to/scripts/kit-env.sh /path/to/example
#
# Optional:
#   CHROME_BIN          Chrome or Chromium executable
#   KIT_OFFLINE=1       block non-local network from Node and skip npm registry
#   KIT_SANDBOX=1       keep HOME, temp and caches under .runtime inside the kit
#   OUT_DIR             rendered video directory (default: <kit>/out)
#   HF_HOME             model cache (default: <kit>/models)
#   CHROME_GL           swiftshader (default) or hardware

if [[ "${KIT_ENV_READY:-0}" == 1 ]]; then
  return 0 2>/dev/null || exit 0
fi

_KIT_EXAMPLE="${1:-}"
if [[ -z "$_KIT_EXAMPLE" ]]; then
  echo "usage: source scripts/kit-env.sh <example-dir>" >&2
  return 1 2>/dev/null || exit 1
fi

EXAMPLE_DIR="$(cd "$_KIT_EXAMPLE" && pwd)"
KIT_ROOT="$(cd "$EXAMPLE_DIR/../.." && pwd)"
export EXAMPLE_DIR KIT_ROOT
export OUT_DIR="${OUT_DIR:-$KIT_ROOT/out}"
export HF_HOME="${HF_HOME:-$KIT_ROOT/models}"
mkdir -p "$OUT_DIR" "$HF_HOME"

if [[ -x "$KIT_ROOT/.venv/bin/python" ]]; then
  export PATH="$KIT_ROOT/.venv/bin:$PATH"
fi

if [[ -z "${CHROME_BIN:-}" ]]; then
  if [[ -n "${PUPPETEER_EXECUTABLE_PATH:-}" && -x "${PUPPETEER_EXECUTABLE_PATH}" ]]; then
    CHROME_BIN="$PUPPETEER_EXECUTABLE_PATH"
  else
    for _name in google-chrome google-chrome-stable chromium chromium-browser; do
      if command -v "$_name" >/dev/null 2>&1; then
        CHROME_BIN="$(command -v "$_name")"
        break
      fi
    done
  fi
fi
export CHROME_BIN
if [[ -n "${CHROME_BIN:-}" ]]; then
  export PUPPETEER_EXECUTABLE_PATH="$CHROME_BIN"
  export HYPERFRAMES_BROWSER_PATH="$CHROME_BIN"
fi
export PUPPETEER_SKIP_DOWNLOAD=1
export CHROME_GL="${CHROME_GL:-swiftshader}"

export DO_NOT_TRACK=1
export HYPERFRAMES_TELEMETRY_DISABLED=1
export HYPERFRAMES_NO_TELEMETRY=1
export HYPERFRAMES_NO_UPDATE_CHECK=1
export HYPERFRAMES_SKIP_SKILLS=1
export HYPERFRAMES_NO_AUTO_INSTALL=1
export HYPERFRAMES_NO_OPTIONAL_INSTALL=1
export HF_HUB_DISABLE_TELEMETRY=1
export HF_TELEMETRY_DISABLED=1
export npm_config_audit=false
export npm_config_fund=false
export npm_config_update_notifier=false
export NO_UPDATE_NOTIFIER=1
export PIP_DISABLE_PIP_VERSION_CHECK=1
export PYTHONDONTWRITEBYTECODE=1
export CI="${CI:-1}"

if [[ "${KIT_SANDBOX:-0}" == 1 ]]; then
  export HOME="$KIT_ROOT/.runtime/home"
  export TMPDIR="$KIT_ROOT/.runtime/tmp"
  export XDG_CACHE_HOME="$KIT_ROOT/.runtime/cache"
  export XDG_CONFIG_HOME="$HOME/.config"
  export XDG_DATA_HOME="$HOME/.local/share"
  export XDG_RUNTIME_DIR="$HOME/runtime"
  export npm_config_cache="$XDG_CACHE_HOME/npm"
  export PIP_CACHE_DIR="$XDG_CACHE_HOME/pip"
  mkdir -p "$HOME" "$TMPDIR" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_RUNTIME_DIR"
  chmod 700 "$XDG_RUNTIME_DIR"
fi

if [[ "${KIT_OFFLINE:-0}" == 1 ]]; then
  export npm_config_offline=true
  export HF_HUB_OFFLINE=1
  export NODE_OPTIONS="--require=${EXAMPLE_DIR}/offline.cjs${NODE_OPTIONS:+ ${NODE_OPTIONS}}"
  export HTTP_PROXY="${KIT_OFFLINE_PROXY:-http://127.0.0.1:9}"
  export HTTPS_PROXY="$HTTP_PROXY"
  export NO_PROXY="${NO_PROXY:-127.0.0.1,localhost,::1}"
fi

ensure_node_modules() {
  if [[ -x node_modules/.bin/hyperframes ]]; then
    return 0
  fi
  if [[ "${KIT_OFFLINE:-0}" == 1 ]]; then
    npm ci --offline --ignore-scripts
  else
    npm ci
  fi
}

export KIT_ENV_READY=1
