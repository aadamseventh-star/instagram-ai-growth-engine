#!/bin/bash
# stills.sh film out.jpg cols t1,t2.. ; 4 parallel browsers
cd "$(dirname "$0")/$1"; rm -rf st; IFS=, read -ra T <<< "$4"; n=${#T[@]}
for k in 0 1 2 3; do L=""; for ((i=k;i<n;i+=4)); do L="$L,${T[i]}"; done; [ -n "$L" ] && (GL=swiftshader PX=${PX:-0.6} timeout 100 node render.mjs stills ${L:1} st 2>&1 | grep -vE "^still|GPU stall|flip[AW]" | head -5) & done; wait
r=$(( (n+$3-1)/$3 )); ls st | sort -t_ -k2 -g | sed "s/^/file 'st\//;s/$/'/" > st.txt; ffmpeg -v error -y -f concat -i st.txt -vf "scale=${WD:-300}:-1,tile=$3x$r:padding=4" -frames:v 1 $2
