#!/bin/bash
# renders the whole film with 4 workers pulling 12 chunks
cd "$(dirname "$0")"; N=$(python3 -c "import json,math;print(round((json.load(open('tl_C.json'))[-1]['end']+3.3)*30))"); C=$(( (N+15)/16 ))
seq 0 15 | xargs -P4 -I{} bash -c 'i={}; node render.mjs seg/$(printf %02d $i).mp4 $((i*'$C')) $(((i+1)*'$C'))'
rm -f seg/list; for i in $(seq -w 0 15); do echo "file '$i.mp4'" >> seg/list; done
ffmpeg -v error -y -f concat -i seg/list -c copy clean_v.mp4 && ffprobe -v error -count_packets -show_entries stream=nb_read_packets,duration -of csv=p=0 clean_v.mp4; echo want $N
