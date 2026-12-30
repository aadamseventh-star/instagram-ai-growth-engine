#!/bin/bash
cd "$(dirname "$0")/$1"; F=$1.mp4
ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels,duration -show_entries format=size,bit_rate -of default=nw=1 $F | paste -sd' '
(ffmpeg -hide_banner -i $F -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tail -2 | paste -sd' ')&
(echo "black/freeze:" $(ffmpeg -hide_banner -i $F -vf "blackdetect=d=0.1:pix_th=0.05,freezedetect=n=-55dB:d=0.7" -an -f null - 2>&1 | grep -oE "black_start.*|freeze_(start|end): [0-9.]+" | paste -sd' '))&
wait; sha256sum $F
