#!/bin/bash
# resumable 1080x1920/30 clean render: 4 workers, 4-second segments, finished segments are skipped
cd /tmp/claude-0/s/510326902615/scratchpad/b6; export GL=swiftshader PX=1.5
seg() { f=$1; a=$2; b=$3; o=$f/seg/$(printf %02d $a); [ -s $o.mp4 ] && return
 (cd $f && node render.mjs video seg/$(printf %02d $a).tmp.mp4 30 $a $b > seg/$(printf %02d $a).log 2>&1) && mv $o.tmp.mp4 $o.mp4 && echo "$(date +%T) $f $a"; }
export -f seg
for f in f1-bolt f2-snail f3-nozzle f4-golf f5-space f6-bearing; do mkdir -p $f/seg
 d=$(grep -oP 'export const DURATION = \K[0-9.]+' $f/src/shots.js); for a in $(seq 0 4 40); do awk "BEGIN{exit !($a<$d)}" && echo $f $a $((a+4)); done; done | xargs -P 4 -L 1 bash -c 'seg $0 $1 $2'
echo ALLDONE
