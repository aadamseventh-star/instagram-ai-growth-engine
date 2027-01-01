# render clean picture in 4 parallel parts, join
cd "$(dirname $0)"; n=0; for r in "0 15.375" "15.375 30.75" "30.75 46.125" "46.125 61.8"; do ../v/bin/python edit.py seg/p$n.mp4 $r & n=$((n+1)); done; wait
for i in 0 1 2 3; do echo "file seg/p$i.mp4"; done > list.txt; ffmpeg -v error -y -f concat -i list.txt -c copy clean_v.mp4; ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 clean_v.mp4
