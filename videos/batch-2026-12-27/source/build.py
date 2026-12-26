# build.py <film>...: body.js + narration timings -> src/shots.js
import sys,re,json,shutil
for v in sys.argv[1:]:
    for f in ('k.js','x.js'):
        try: shutil.copy(f,f'{v}/src/{f}')
        except FileNotFoundError: pass
    for f in ('main.js',): shutil.copy(f'base/src/{f}',f'{v}/src/{f}')
    shutil.copy('base/render.mjs',f'{v}/render.mjs')
    b=open(f'{v}.body.js').read(); L=json.load(open(f'{v}/audio/lines.json')); D=round(L[-1]['start']+L[-1]['dur']+.55,2)
    m=re.search(r'export const SHOTS = \[(.*?)\n\];',b,re.S); it=re.findall(r'\[([\d.]+), (\w+)\]',m[1])
    s='export const SHOTS = [\n'+''.join(f'  {{ start: {a}, end: {it[i+1][0] if i+1<len(it) else "DURATION + 1"}, build: {n} }},\n' for i,(a,n) in enumerate(it))+'];'
    names=sorted(set(re.findall(r'\b(\w+)\b',re.search(r'export \{(.*?)\}',open('k.js').read())[1]))|set(re.findall(r'export const (\w+)',open('k.js').read()))|set(re.findall(r'export function (\w+)',open('k.js').read())))
    names=[n for n in names if n not in re.findall(r'^(?:const|function) (\w+)',b,re.M)]
    open(f'{v}/src/shots.js','w').write('import { '+', '.join(names)+" } from './k.js';\nexport const CAPTIONS = [];\nexport const FADES = [];\n"+f'export const DURATION = {D};\n'+b.replace(m[0],s))
    print(v,D,len(it),'shots')
