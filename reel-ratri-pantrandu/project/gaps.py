import sys; sys.path.insert(0,'film'); from voice import *
T=[(0,4.967),(4.967,2.334),(7.301,1.896),(9.197,2.41),(11.607,4.103),(15.71,3.137),(18.847,4.385),(23.232,5.486),(28.718,3.313),(32.031,4.98),(37.011,3.51),(40.521,3.163),(43.684,3.062),(46.746,3.96)]
y=load('ratri/raw.mp3'); h=int(.01*SR)
for i,(a,d) in enumerate(T):
    s=y[int(a*SR):int((a+d)*SR)]; n=len(s)//h; e=np.sqrt((s[:n*h].reshape(n,h)**2).mean(1)); pk=np.percentile(e,95); on=e>pk*.06
    k=np.where(on)[0]; g=[]; p=k[0]
    for q in k[1:]:
        if q-p>11: g.append((round((p+1)*.01,2),round(q*.01,2)))
        p=q
    print('%02d'%(i+1),'on',k[0]*.01,'off',round((k[-1]+1)*.01,2),'pk',round(20*np.log10(pk),1),g)
