#!/usr/bin/env bash
# Setup for Claude Code cloud sessions, instead of setup.sh: uses the Chromium and Playwright already on
# the machine and downloads everything else /zach-d-films needs, in parallel. Safe to run again.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
M="$KIT/models"; P=sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
mkdir -p "$M"
get() { [ -s "$M/$1" ] || { curl -sSfL --retry 3 -o "$M/$1.part" "$2" && mv "$M/$1.part" "$M/$1"; }; }
node_pkgs() {
  cd "$KIT"
  [ -d node_modules/three ] || PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci --silent --no-audit --no-fund
  rm -rf node_modules/playwright
  ln -s "$(npm root -g)/playwright" node_modules/playwright
}
venv() {
  [ -x "$KIT/.venv/bin/python" ] || python3 -m venv "$KIT/.venv"
  "$KIT/.venv/bin/python" -m pip install -q --disable-pip-version-check numpy scipy soundfile kokoro-onnx sherpa-onnx
}
parakeet() {
  [ -s "$M/$P/tokens.txt" ] || { rm -rf "$M/.tmp" && mkdir "$M/.tmp" &&
    curl -sSfL --retry 3 -o "$M/.tmp/p.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$P.tar.bz2" &&
    tar xjf "$M/.tmp/p.tar.bz2" -C "$M/.tmp" && rm -rf "${M:?}/$P" && mv "$M/.tmp/$P" "$M/$P" && rm -rf "$M/.tmp"; }
}
pids=()
node_pkgs & pids+=($!)
venv & pids+=($!)
parakeet & pids+=($!)
get kokoro-v1.0.onnx "$K/kokoro-v1.0.onnx" & pids+=($!)
get voices-v1.0.bin "$K/voices-v1.0.bin" & pids+=($!)
for p in "${pids[@]}"; do wait "$p"; done
echo ready
