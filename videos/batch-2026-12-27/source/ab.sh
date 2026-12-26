# two competing 2 s openings per film at phone size (540x960, 15 fps)
cd /tmp/claude-0/s/510326902615/scratchpad/b6; mkdir -p ab; export GL=swiftshader PX=0.75
one() { f=$1; b=$2; d=ab/$f-$3; mkdir -p $d; cp -r $f/src $f/index.html $f/render.mjs $d/; cp -r $f/fonts $f/assets $f/package.json $d/ 2>/dev/null; ln -sfn "$(readlink -f $f/node_modules)" $d/node_modules
 [ $3 = b ] && sed -i "s/^export const SHOTS = \[/export const SHOTS = [\n  { start: 0, end: 2.2, build: $b },/; " $d/src/shots.js && python3 - $d/src/shots.js <<'P'
import sys,re; p=sys.argv[1]; s=open(p).read(); i=s.index('export const SHOTS'); a,b=s[:i],s[i:]; L=b.split('\n'); open(p,'w').write(a+'\n'.join(L[:2]+['  { start: 2.2, end: 99, build: hook }','];']))
P
 (cd $d && node render.mjs video ../$f-$3.mp4 15 0 2 > log 2>&1; tail -1 log); }
for p in "f1-bolt slowSnap" "f2-snail beach" "f3-nozzle rise" "f4-golf result" "f5-space join" "f6-bearing hammer"; do set -- $p; (one $1 $2 a) & (one $1 $2 b) & [ $(jobs -r | wc -l) -ge 4 ] && wait; done; wait
