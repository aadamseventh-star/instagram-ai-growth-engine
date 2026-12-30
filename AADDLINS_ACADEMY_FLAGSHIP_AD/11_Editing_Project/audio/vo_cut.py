"""Cut the single Malayalam take into lines, spacing list phrases to land on their pictures. usage: vo_cut.py take.wav"""
import sys,os,json,numpy as np,soundfile as sf
H=os.path.dirname(os.path.abspath(__file__));x,sr=sf.read(sys.argv[1]);P=.05
C={'L1':[(0,3.98)],'L2':[(4.68,6.54),(6.98,8.47),(9.04,11.95)],'L3':[(12.52,14.45)],'L4':[(14.98,16.35),(16.81,18.24),(18.64,19.42),(19.83,21.68),(22.15,23.27)],'L4a':[(14.98,16.35),(16.81,18.24),(18.64,19.42)],'L5':[(23.85,26.91)],'L6':[(27.49,29.9),(30.43,34.2)],'L7':[(34.77,36.01)],'L8':[(36.41,37.93)],'L9':[(38.2,39.75)],'L10':[(40.15,41.88)],'L11':[(42.49,43.85),(44.38,46.69),(47.33,50.93)]}
OFF={'L4':[0,2.25,4.25,5.85,8.1],'L4a':[0,1.5,3.05],'L11':[0,2.1,5.0]};SP={}
def seg(a,b):
    y=x[max(0,int((a-P)*sr)):int((b+P)*sr)].copy();n=int(.02*sr);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);return y
def write(k,parts,off):
    o=np.zeros(int((off[-1]+.01)*sr)+len(parts[-1]))
    for p,f in zip(parts,off):i=int(f*sr);o[i:i+len(p)]+=p
    sf.write(k,o,sr);return len(o)/sr
for k,c in C.items():
    off=OFF.get(k,[a-c[0][0] for a,_ in c]);d=write(f'{H}/vo_ml/{k}.wav',[seg(*z) for z in c],off);SP[k]=[round(o,2) for o in off[1:]];print(k,round(d,2),SP[k])
SP.update({'E2':[2.35,4.5],'E4':[2.2,4.2,5.75,8.0],'E6':[2.4],'E8':[1.3]})  # set in vo_en.py
json.dump(SP,open(H+'/splits.json','w'))
