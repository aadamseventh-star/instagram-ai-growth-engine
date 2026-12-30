#!/usr/bin/env bash
# Download ten video-editing repositories at reviewed versions and make their skills available to Claude Code.
# Downloads files and creates links only. Runs no code from the repositories.
# Usage: tools/video-skills/install.sh [download folder]   (default: folder above this project; about 2 GB)
set -euo pipefail
BASE="${1:-$(cd "$(dirname "$0")/../../.." && pwd)}"; SK="$HOME/.claude/skills"; mkdir -p "$SK"
export GIT_LFS_SKIP_SMUDGE=1
get(){ # owner/repo commit
  local d="$BASE/${1,,}"
  if [ ! -d "$d/.git" ]; then
    mkdir -p "$d"; git -C "$d" init -q; git -C "$d" remote add origin "https://github.com/$1"
    git -C "$d" fetch -q --depth 1 origin "$2"; git -C "$d" checkout -q FETCH_HEAD
  fi
  [ "$(git -C "$d" rev-parse HEAD)" = "$2" ] || echo "note: $1 is not at the reviewed version"
}
link(){ # folder holding SKILL.md, relative to BASE
  local n="${2:-$(basename "$1")}"
  [ -f "$BASE/$1/SKILL.md" ] || { echo "missing: $1"; return 1; }
  if [ -e "$SK/$n" ] && [ ! -L "$SK/$n" ]; then echo "skipped $n: a different skill has that name"; return 0; fi
  ln -sfn "$BASE/$1" "$SK/$n"; echo "ready: $n"
}
get heygen-com/hyperframes 5f22c7d692a1ab2b87de4f9c2e947c8c8fa002ec
get OpenMontageInc/openmontage cdf36a075870201b164c1d865c00dbf7243c9ac0
get browser-use/video-use 43cfc566833548093455c9d4a46bd69913b7e552
get lemomo-ai/lemo-opuscar 439b98af08b04400f8fd8a8dd19cd773c0c96532
get Vincentwei1021/video-shotcraft 7c8f06b6720833a48809f2201d8085b78fa4a486
get zhouxiaoka/autoclip f7636402b3c0b5a79124bf691e68aa34c9786ed7
get nexu-io/openmotion 7390abc9237e80bf1846d5975f00a532c5c5466c
get JuneYaooo/rea-video fc2879f92e7392311aa312bbba2fe5c1a7c30362
get kajisho5/ffmpeg-skill 7e14f322ed0a9a42a2dbee53eb53cc3bd3cc025c
get latent-spaces/brag 51a7c5adb8d8dbd766882b12aa35dd167dfa358f

for s in hyperframes hyperframes-cli hyperframes-registry media-use slideshow style-sampling reverse-any-video; do link heygen-com/hyperframes/skills/$s; done
link browser-use/video-use
link lemomo-ai/lemo-opuscar/plugin/skills/lemo-opuscar
link vincentwei1021/video-shotcraft
link zhouxiaoka/autoclip/skills/autoclip
for s in "$BASE"/nexu-io/openmotion/skills/openmotion*/; do link "nexu-io/openmotion/skills/$(basename "$s")"; done
link juneyaooo/rea-video/skills/rea-video
link kajisho5/ffmpeg-skill/skills/ffmpeg-skill
for s in brag brag-slim; do link latent-spaces/brag/skills/$s; done
# OpenMontage is a whole workspace, not a skill: open its folder and start from AGENT_GUIDE.md.
echo "OpenMontage workspace: $BASE/openmontageinc/openmontage"
