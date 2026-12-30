#!/bin/bash
# render_all.sh <outdir> <jobs> cut:aspect:scale ...   renders in 120-frame chunks in parallel, then joins them losslessly
cd "$(dirname "$0")"; O=$1; J=$2; shift 2; mkdir -p "$O"
for x in "$@"; do IFS=: read c a s <<<"$x"; n=$(node --input-type=module -e "import('./cuts.js').then(m=>console.log(Math.round(m.total('$c')*24)))"); for((i=0;i<n;i+=120)); do e=$((i+120<n?i+120:n)); printf '%s %s %s %s/%s_%s_%s_%05d.mp4 %d-%d\n' $c $a $s "$O" $c $a $s $i $i $e; done; done | xargs -P $J -L1 ./chunk.sh 2>&1 | tail -n 400
for x in "$@"; do k=${x//:/_}; ls "$O"/${k}_?????.mp4 | sed "s/.*/file '&'/" > "$O/$k.txt"; ffmpeg -y -v error -f concat -safe 0 -i "$O/$k.txt" -c copy "$O/$k.mp4" && echo "joined $k $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width,height -of csv=p=0 "$O/$k.mp4")"; done
