#!/bin/bash
# sheet.sh name t1,t2,...  -> contact sheet (4 workers)
cd "$(dirname "$0")"; n=$1; rm -rf st_$n; mkdir st_$n; IFS=, read -ra A <<<"$2"; for w in 0 1 2 3; do l=""; for i in "${!A[@]}"; do [ $((i%4)) = $w ] && l="$l,${A[$i]}"; done; [ -n "$l" ] && node shot.mjs st_$n/ "${l:1}" & done; wait
f=(); for x in "${A[@]}"; do f+=(-i st_$n/$x.jpg); done; N=${#A[@]}; ffmpeg -v error -y "${f[@]}" -filter_complex "$(for i in $(seq 0 $((N-1))); do printf "[$i]scale=400:-1[a$i];"; done)$(for i in $(seq 0 $((N-1))); do printf "[a$i]"; done)xstack=inputs=$N:layout=$(python3 -c "print('|'.join(f'{(i%5)*400}_{(i//5)*711}' for i in range($N)))")" -frames:v 1 $n.jpg
