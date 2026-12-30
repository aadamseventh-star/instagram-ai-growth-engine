#!/bin/bash
# ./build.sh <video> <workdir with <video>_voice.wav>   (NODE_PATH=$(npm root -g)); one file under 100 MiB for both platforms
set -e; cd "$(dirname "$0")/src"; V=$1; W=$2; mkdir -p ../out
[ -f $W/$V.mp4.txt ] || node render.js $V video $W/$V.mp4 60 4
[ -f $W/$V.wav ] || python3 audio.py $V $W/${V}_voice.wav $W/$V.wav
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $W/$V.wav); BR=$(python3 -c "print(min(14000,int(94e6*8/$D/1000-330)))")
M=$(ffmpeg -hide_banner -i $W/$V.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -loglevel error -f concat -safe 0 -i $W/$V.mp4.txt -i $W/$V.wav -map 0:v -map 1:a -c:v libx264 -preset ${PRESET:-medium} -profile:v high -level 4.2 -b:v ${BR}k -maxrate $((BR*5/4))k -bufsize $((BR*3/2))k -g 120 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),alimiter=limit=0.82:level=false,aresample=48000" -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart ../out/${V}_final_1080x1920.mp4
