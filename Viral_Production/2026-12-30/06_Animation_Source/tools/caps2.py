# word timings -> captions.ass (burned in) + <film>.srt ; 1-3 words, breaks at punctuation
import sys,json,re,os
SMALL={'a','an','the','at','to','of','in','on','and','or','but','for','with','by','it','is','like','as','so','that','your','its'}
def chunks(W):
    # split into phrases at punctuation, then into 1-3 word captions, never ending on a small word if avoidable
    out,ph=[],[]
    for w in W:
        ph.append(w)
        if re.search(r'[.,?!;:]$',w['w']):
            out+=split(ph); ph=[]
    return out+(split(ph) if ph else [])
def split(p):
    best={0:(0,[])}
    for j in range(1,len(p)+1):
        o=[]
        for n in (1,2,3):
            if j-n in best:
                g=p[j-n:j]; t=' '.join(x['w'] for x in g)
                c=best[j-n][0]+(j-n>0)*1+(len(t)>17)*6+(j<len(p) and g[-1]['w'].lower() in SMALL)*2.5+(n==1 and len(p)>1)*1.2
                o.append((c,best[j-n][1]+[g]))
        best[j]=min(o,key=lambda x:x[0])
    return best[len(p)][1]
f=sys.argv[1]; W=json.load(open(f'{f}/audio/vo.words.json')); D=float(re.search(r'DURATION = ([\d.]+)',open(f'{f}/src/shots.js').read())[1])
G=chunks(W); ts=lambda t,s:f"{int(t//3600):0{1 if s=='.' else 2}d}:{int(t//60%60):02d}:{int(t%60):02d}{s}"+(f"{int(t%1*100):02d}" if s=='.' else f"{int(t%1*1000):03d}")
E=[];
for i,g in enumerate(G):
    a=g[0]['s']; b=min(G[i+1][0]['s'] if i+1<len(G) else D, g[-1]['e']+.35); E.append((a,b,' '.join(x['w'] for x in g)))
import json as _j
KEY=set(_j.load(open('keys.json'))[f])
def hi(g):
    return ' '.join(('{\\1c&H2BD0FF&}'+re.sub(r'[.,;:]+$','',x['w'])+'{\\1c&HFFFFFF&}') if re.sub(r'\W','',x['w'].lower()) in KEY else x['w'] for x in g)
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Montserrat Thin ExtraBold,118,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,-1,0,1,8,3,5,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(f'{f}/captions.ass','w').write(H+''.join(f"Dialogue: 0,{ts(a,'.')},{ts(b,'.')},C,,0,0,0,,{{\\pos(500,1400)\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{re.sub(r'[.,;:]+$','',t)}\n" for (a,b,t) in [(a,b,hi(g)) for (a,b,_),g in zip(E,G)]))
open(f'{f}/{f}.srt','w').write(''.join(f"{i+1}\n{ts(a,',')} --> {ts(b,',')}\n{t}\n\n" for i,(a,b,t) in enumerate(E)))
print(f,len(E),'captions; longest:',max((t for *_,t in E),key=len),'; shortest %.2fs'%min(b-a for a,b,_ in E))
