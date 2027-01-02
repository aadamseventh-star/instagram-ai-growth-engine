# caption chunks timed from the voice word boundaries -> caps.json, film.srt
import json,re
EM={'ആരുമറിയാതെ','വാതിലടയ്ക്കും.','പുരുഷന്റെ','കാത്തിരിക്കും.’','തുറന്നു.','ക്ലാസ്സായിരുന്നു.','ഞാൻ.','അവൾ.','ചായ','എസ്.ഐ.','ഭാര്യയെ','സല്യൂട്ട്','നിങ്ങളായിരുന്നു,','കാത്തിരിക്കും.'}
out=[]
for L in json.load(open('tl_C.json')):
    ws=L['text'].split(); T=L['words']; n=len(ws)
    if len(T)!=n: print('wordcount',L['id'],n,len(T),[w[2] for w in T])
    tm=[(T[min(i,len(T)-1)][0],T[min(i,len(T)-1)][1]) for i in range(n)]
    parts=[];cur=[]
    for i,w in enumerate(ws):
        cur.append(i)
        if w[-1] in '.…?’' and w not in('ഡി.ജി.പി.','പി.എസ്.സി.','എസ്.ഐ.'): parts.append(cur);cur=[]
    if cur: parts.append(cur)
    g=[parts[0]]
    for q in parts[1:]:
        if False: g.append(q)
        elif len(' '.join(ws[i] for i in g[-1]+q))<=30 and L['id'] not in('01','04','06','08','09','10','12','13','14'): g[-1]=g[-1]+q
        else: g.append(q)
    for k,q in enumerate(g):
        a=(L['start'] if k==0 else tm[q[0]][0])-.05; b=tm[g[k+1][0]][0]-.07 if k+1<len(g) else L['end']+.45
        out.append({'id':L['id'],'a':a,'b':b,'w':[[ws[i],2 if L['id']=='XX' else int(ws[i] in EM)] for i in q]})
for x,y in zip(out,out[1:]): x['b']=min(x['b'],y['a']-.03)
json.dump(out,open('caps.json','w'),ensure_ascii=False)
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
open('film.srt','w').write('\n'.join(f"{i+1}\n{f(max(0,c['a']))} --> {f(c['b'])}\n{' '.join(w for w,_ in c['w'])}\n" for i,c in enumerate(out)))
print(len(out),'captions, min dur',min(c['b']-c['a'] for c in out)); 
for c in out: print(round(c['a'],2),round(c['b']-c['a'],2),' '.join(w for w,_ in c['w']))
