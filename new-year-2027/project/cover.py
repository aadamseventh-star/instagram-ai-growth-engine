"""Cover / thumbnail frames, drawn with the film's own rig. Safe inside IG 4:5 and 1:1 grid crops."""
from render import *; import film
from PIL import Image
def make(out,lines,t=15.9,ss=2):
    keep=film.words; film.words=lambda *a,**k:None
    S=surf(ss); c=S.getCanvas(); c.save(); c.scale(ss,ss); c.save(); c.translate(540,1330); c.scale(1.0,1.0); c.translate(-540,-1330); film.frame(c,t); c.restore(); film.words=keep
    c.drawRect(skia.Rect.MakeWH(W,760),skia.Paint(Shader=lgrad((0,0),(0,760),[rgb('#060914',.75),rgb('#060914',.45),rgb('#060914',0)],[0,.6,1])))
    for y,sz,ws in lines: keep(c,99,y,sz,[(w,0,col) for w,col in ws],grow=0)
    c.restore(); Image.fromarray(S.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]).resize((1080,1920),Image.LANCZOS).save(out,quality=95)
os.makedirs('../cover',exist_ok=True)
make('../cover/instagram_cover.jpg',[(400,176,[('Before','#f4efe6'),('2026','#f2b13c')]),(565,176,[('ends…','#f4efe6')])])
make('../cover/youtube_thumbnail.jpg',[(400,176,[('The','#f4efe6'),('one','#f4efe6'),('who','#f4efe6')]),(570,196,[('stayed.','#f2b13c')])])
