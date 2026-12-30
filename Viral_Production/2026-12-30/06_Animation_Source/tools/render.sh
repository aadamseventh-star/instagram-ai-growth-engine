#!/bin/bash
# render.sh film [parts]: 1080x1920 silent video, parts in parallel on whole-frame boundaries
cd "$(dirname "$0")/$1"; N=${2:-4}; D=$(grep -oP 'DURATION = \K[\d.]+' src/shots.js); rm -f part_*.mp4 rlog_*
for ((i=0;i<N;i++)); do a=$(python3 -c "import math;n=math.floor($D*${FPS:-30});print(round(n*$i/$N)/${FPS:-30}+1e-4)"); b=$(python3 -c "import math;n=math.floor($D*${FPS:-30});print(round(n*($i+1)/$N)/${FPS:-30}+1e-4)"); GL=swiftshader PX=1.5 node render.mjs video part_$i.mp4 ${FPS:-30} $a $b > rlog_$i 2>&1 & done; wait
for ((i=0;i<N;i++)); do echo "file part_$i.mp4"; done > parts.txt; ffmpeg -v error -y -f concat -i parts.txt -c copy silent.mp4; echo done frames $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 silent.mp4) expect $(python3 -c "import math;print(math.floor($D*${FPS:-30}))")
