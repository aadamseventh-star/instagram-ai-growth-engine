#!/bin/bash
# Full rebuild: NODE_PATH=$(npm root -g) ./build.sh
set -e; cd "$(dirname "$0")/src"; W=${W:-/tmp/vesuvius}; mkdir -p $W ../out
[ -f $W/v.mp4.txt ] || node render.js video $W/v.mp4 60 4
python3 audio.py $W/a.wav
M=$(ffmpeg -hide_banner -i $W/a.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -loglevel error -f concat -safe 0 -i $W/v.mp4.txt -i $W/a.wav -map 0:v -map 1:a -c:v libx264 -preset ${PRESET:-medium} -profile:v high -level 4.2 -b:v 18M -minrate 15M -maxrate 24M -bufsize 36M -x264-params nal-hrd=vbr -g 120 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),alimiter=limit=0.82:level=false,aresample=48000" -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart ../out/vesuvius_final_1080x1920.mp4
