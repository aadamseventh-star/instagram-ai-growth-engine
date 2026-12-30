#!/bin/bash
# finish.sh film: captions burned in, sound mixed, H.264 high + AAC 48 kHz, about -14 LUFS
cd "$(dirname "$0")"; F=$1; P=$PWD/../old/.claude/kit/.venv/bin/python; [ -n "$NOCAPS" ] || python3 caps2.py $F; cd $F; $P sfx.py
J=$(ffmpeg -hide_banner -i audio/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'); g(){ echo "$J" | grep "\"$1\"" | grep -oP -- '-?[\d.]+(?=",?$)'; }
ffmpeg -v error -y -i silent.mp4 -i audio/mix.wav -vf "ass=captions.ass:fontsdir=../fonts" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:v libx264 -preset slow -crf 16 -profile:v high -level 4.2 -pix_fmt yuv420p -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $F.mp4
cd ..; ./qa.sh $F
