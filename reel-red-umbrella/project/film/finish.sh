#!/bin/bash
# after renderall.sh: burns captions, makes clean version, collects deliverables
cd "$(dirname "$0")"; source ../v/bin/activate; O=/home/user/instagram-ai-growth-engine/reel-red-umbrella; mkdir -p out
python burn.py out/chuvanna-kuda_reel_subtitled.mp4 & 
ffmpeg -v error -y -i clean_v.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 20M -profile:v high -level 4.2 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/chuvanna-kuda_reel_clean.mp4 & wait
cp voice_C.wav out/voiceover.wav; cp score_only.wav out/background-score.wav; cp film.srt out/subtitles_ml.srt; cp cover.jpg out/cover.jpg; ls -la out
