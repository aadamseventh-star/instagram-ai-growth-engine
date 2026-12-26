# still.sh <film> <t,t,...> [cols]: quick half-size stills -> <film>.jpg
cd /tmp/claude-0/s/510326902615/scratchpad/b6; python3 build.py $1; cd $1; rm -rf st; export GL=swiftshader PX=${PX:-0.75}
IFS=, read -ra T <<< "$2"; n=${#T[@]}; h=$(( (n+3)/4 )); pids=
for k in 0 1 2 3; do s=$(IFS=,; echo "${T[*]:$((k*h)):$h}"); [ -n "$s" ] && node render.mjs stills $s st > st_$k.log 2>&1 & done; wait
grep -hE "pageerror|Error" st_*.log | sort | uniq -c | head; python3 - "$1" "${3:-5}" <<'P'
import sys,glob,subprocess
f=sorted(glob.glob('st/*.png'),key=lambda p:float(p[5:-4])); c=int(sys.argv[2]); r=-(-len(f)//c)
subprocess.run(['ffmpeg','-y','-v','error']+sum([['-i',x] for x in f],[])+['-filter_complex',''.join(f'[{i}:v]scale=400:-1[a{i}];' for i in range(len(f)))+''.join(f'[a{i}]' for i in range(len(f)))+(f'xstack=inputs={len(f)}:layout='+'|'.join(f'{(i%c)*400}_{(i//c)*711}' for i in range(len(f)))+':fill=black' if len(f)>1 else 'null'),'-frames:v','1','-q:v','3',f'../{sys.argv[1]}.jpg'])
P
