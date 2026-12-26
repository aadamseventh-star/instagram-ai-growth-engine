#!/bin/bash
# finish.sh <film>: clean master (no captions) + captioned YouTube and Instagram files, with levelled audio
cd /tmp/claude-0/s/510326902615/scratchpad/b6; f=$1
D=$(grep -oP 'export const DURATION = \K[0-9.]+' $f/src/shots.js); need=$(awk "BEGIN{n=int($D/4);if(n*4<$D)n++;print n}"); have=$(ls $f/seg/??.mp4 | wc -l); [ $have = $need ] || { echo "$f: $have of $need segments, not joined"; exit 1; }
for s in $f/seg/??.mp4; do echo "file '$PWD/$s'"; done > $f/list.txt
# two-pass loudness so the target is hit without pumping
C="acompressor=threshold=-18dB:ratio=3:attack=5:release=120:makeup=2"
J=$(ffmpeg -hide_banner -nostats -i $f/audio/mix.wav -af "$C,loudnorm=I=-14:TP=-2:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | grep "\"$1\"" | grep -oE -- '-?[0-9.]+' | tail -1; }
ffmpeg -y -v error -i $f/audio/mix.wav -af "$C,loudnorm=I=-14:TP=-2:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),alimiter=limit=0.78:level=false" -ar 48000 -ac 2 $f/audio/final.wav
T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -pix_fmt yuv420p"
A="-c:a aac -b:a 256k -ar 48000 -movflags +faststart"
ffmpeg -y -v error -f concat -safe 0 -i $f/list.txt -i $f/audio/final.wav -map 0:v -map 1:a -c:v copy $A -shortest out/$f-clean.mp4
V="-vf ass=$f/captions.ass:fontsdir=fonts,fps=30"
ffmpeg -y -v error -i out/$f-clean.mp4 $V -c:v libx264 -preset fast -crf 16 -profile:v high -g 30 $T -c:a copy -movflags +faststart out/$f-youtube.mp4
ffmpeg -y -v error -i out/$f-clean.mp4 $V -c:v libx264 -preset fast -crf 18 -maxrate 16M -bufsize 24M -profile:v high -g 60 $T -c:a copy -movflags +faststart out/$f-instagram.mp4
cp $f/$f.srt out/
