"""Writes the HyperFrames files (index.html + compositions/*.html) for the 70 s vertical re-edit. Run: python3 gen.py
Times in this file are film seconds; each scene converts them to its own clock."""
import json,os
INK,DEEP,CREAM,GOLD,CORAL,MADDER,MINT='#234541','#0c6b56','#FFFEFA','#F3C766','#db8468','#A94E36','#d6ecea'
EASE='power3.out'
def scene(id,s,e,css,html,js,kind='graphics',lane=3,z=5):
    d=round(e-s,3)
    open(f'compositions/{id}.html','w').write(f'''<template>
<style>
#root{{position:absolute;inset:0;overflow:hidden}}
{css}
</style>
<div id="root" data-composition-id="{id}" data-width="1080" data-height="1920">
{html}
</div>
<script>
{{const tl=gsap.timeline({{paused:true}}),S={s},A=t=>Math.max(0,+(t-S).toFixed(3));
const ft=(q,a,{{now=1,...b}},at,d,ease='{EASE}')=>tl.fromTo(q,a,{{...b,duration:d,ease,immediateRender:!!now}},A(at)); // now:0 = a later move on something already on screen
{js}
tl.set({{}},{{}},{d});window.__timelines["{id}"]=tl}}
</script>
</template>
''')
    return f'<div id="{id}" data-composition-id="{id}" data-composition-src="compositions/{id}.html" data-start="{s}" data-duration="{d}" data-track-index="{lane}" data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index:{z}"></div>'
hosts=[];LINES=[]
WD=json.load(open('widths.json')) if os.path.exists('widths.json') else {}
def fit(txt,size,mx=850):
    LINES.append(txt);return min(size,int(mx/WD[txt]*100)) if txt in WD else size
# ------------------------------------------------------------------ word-by-word captions
# [start, end, top y, colour set, English, lines]; a line = [size, [[word, time], ...]]; a word starting with * is the key word
G=[
[0,3.0,300,'n','What does one dream cost,',[[84,[['ഒരു',-1],['*സ്വപ്നത്തിന്',-1]]],[84,[['എത്ര',-1],['രാത്രികളുടെ',-1]]],[132,[['*ഉറക്കം',-1]]]]],
[3.0,4.68,300,'n','in sleepless nights?',[[140,[['*വില',3.05]]],[92,[['നൽകേണ്ടി',3.4],['വരും?',3.85]]]]],
[4.75,6.95,300,'n','Those who study on the bus.',[[100,[['*ബസ്സിലിരുന്ന്',4.97]]],[84,[['പഠിക്കുന്നവർ',5.7]]]]],
[7.0,9.85,285,'n','Those who open a book after the housework.',[[92,[['*വീട്ടുജോലി',7.05],['കഴിഞ്ഞ്',7.7]]],[84,[['പുസ്തകം',8.25],['തുറക്കുന്നവർ',8.75]]]]],
[9.9,12.45,285,'n','Behind every window still awake,',[[96,[['*ഉറങ്ങാത്ത',9.95],['ഓരോ',10.72]]],[84,[['ജനാലയ്ക്കു',11.16],['പിന്നിലും',11.8]]]]],
[12.48,13.88,285,'n','there is a dream.',[[84,[['ഒരു',12.52]]],[124,[['*സ്വപ്നമുണ്ട്',12.76]]]]],
[14.05,16.2,300,'n','For some, time is the obstacle.',[[84,[['ചിലർക്ക്',14.15]]],[124,[['*സമയമാണ്',14.86]]],[84,[['തടസ്സം',15.55]]]]],
[16.4,18.3,300,'n','For some, circumstance.',[[84,[['ചിലർക്ക്',16.46]]],[116,[['*സാഹചര്യങ്ങൾ',17.1]]]]],
[18.45,19.6,300,'n','And some',[[92,[['മറ്റു',18.5],['ചിലർക്ക്',18.85]]]]],
[19.62,21.85,300,'n','don’t know where to begin.',[[112,[['*എവിടെ നിന്ന്',19.68]]],[84,[['തുടങ്ങണമെന്നറിയില്ല',20.3]]]]],
[22.4,26.1,300,'n','But you are not alone.',[[84,[['പക്ഷേ,',22.44],['നിങ്ങൾ',23.2]]],[140,[['*ഒറ്റയ്ക്കല്ല',23.72]]]]],
[46.2,47.32,290,'n','The questions you got wrong',[[100,[['*തെറ്റിയ',46.24],['ചോദ്യങ്ങൾ',46.68]]]]],
[47.34,50.75,240,'n','come back, for you to practise again.',[[72,[['വീണ്ടും',47.38],['പരിശീലിക്കാൻ',47.84]]],[112,[['*തിരികെയെത്തും',48.62]]]]],
[51.1,53.9,290,'n','A small step forward, every day.',[[84,[['ഓരോ',51.2],['ദിവസവും',51.6]]],[96,[['ഒരു',52.36],['*ചെറിയ',52.6]]],[96,[['*മുന്നേറ്റം',53.1]]]]],
[54.0,55.36,270,'d','And every step',[[92,[['ഓരോ',54.12],['*മുന്നേറ്റവും',54.5]]]]],
[55.38,56.9,270,'d','towards your dream',[[84,[['നിങ്ങളുടെ',55.44]]],[112,[['*സ്വപ്നത്തിലേക്ക്',55.94]]]]],
[56.92,58.75,270,'d','brings it closer.',[[84,[['ഒരു',56.96]]],[124,[['*ചുവടുകൂടി',57.22]]]]],
]
LOW=' style="position:absolute;top:975px;width:900px"'  # under the lit windows
h,j='',''
for i,(s,e,y,cs,en,lines) in enumerate(G):
    L=''
    for a,(sz,ws) in enumerate(lines):
        W=''
        for b,(w,t) in enumerate(ws):
            k=w[0]=='*';w=w.lstrip('*');W+=f'<span class="w{" k" if k else ""}" id="c{i}-{a}-{b}">{w}</span> '
            if t>=0:j+=f'ft("#c{i}-{a}-{b}",{{opacity:0,y:{44 if k else 26},scale:{.86 if k else 1}}},{{opacity:1,y:0,scale:1}},{t},{.3 if k else .2},{chr(39)+("back.out(1.7)" if k else EASE)+chr(39)});\n'
        sz=fit(' '.join(w.lstrip('*') for w,_ in ws),sz)
        L+=f'<div class="l" style="font-size:{sz}px">{W.strip()}</div>'
    j+=f'ft("#g{i}-in",{{opacity:1,y:0}},{{opacity:0,y:-22,now:0}},{e-.13},.11,"power2.in");\n'
    h+=f'<div class="clip g {cs}" id="g{i}" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="0" style="top:{y}px"><div id="g{i}-in">{L}<div class="en"{LOW if s==47.34 else str()}>{en}</div></div></div>\n'
hosts.append(scene('captions',0,59,f'''.g{{position:absolute;left:90px;width:900px;text-align:center;font-family:Anek,Gab;font-weight:700;color:{CREAM};text-shadow:0 3px 22px rgba(4,16,22,.7)}}
.l{{line-height:1.3;white-space:nowrap}}.w{{display:inline-block}}.k{{color:{GOLD};font-weight:800}}
.d{{color:{INK};text-shadow:0 0 26px rgba(255,250,240,.75)}}.d .k{{color:{MADDER}}}
.en{{display:var(--en);font:600 42px/1.3 Fig;margin-top:12px}}''',h,j,'captions',9,20))
# ------------------------------------------------------------------ 1  mock test: one question fills the screen, and is answered
def title(id,l1,l2,sub,en,c=INK,s1=92,s2=112,top=290):
    s1,s2=fit(l1,s1),fit(l2,s2,880)
    return f'<div class="ti" style="top:{top}px;color:{c}"><div id="{id}1" style="font-size:{s1}px">{l1}</div><div id="{id}2" class="b" style="font-size:{s2}px">{l2}</div><div id="{id}3" class="sub">{sub}</div><div class="en">{en}</div></div>'
TI=f'''.ti{{z-index:3;position:absolute;left:60px;width:960px;text-align:center;font-family:Anek,Gab;font-weight:700;line-height:1.22;white-space:nowrap}}.b{{font-weight:800}}.sub{{display:var(--mlsub);font:600 40px/1.4 Fig,Anek;margin-top:14px;opacity:.86}}.en{{display:var(--en);font:600 44px/1.3 Fig;margin-top:14px}}
.bg{{position:absolute;inset:0}}.card{{position:absolute;background:#fffefa;border-radius:34px;box-shadow:0 34px 80px rgba(18,52,48,.28),0 4px 12px rgba(18,52,48,.12);overflow:hidden}}.card img,.im{{display:block;width:100%}}'''
tin=lambda id,t1,t2,t3:f'ft("#{id}1",{{opacity:0,y:50}},{{opacity:1,y:0}},{t1},.32);ft("#{id}2",{{opacity:0,y:70,scale:.9}},{{opacity:1,y:0,scale:1}},{t2},.4,"back.out(1.5)");ft("#{id}3",{{opacity:0}},{{opacity:1}},{t3},.3,"none");\n'
hosts.append(scene('mock',28.5,32.5,TI+f'''#mk-bg{{background:radial-gradient(circle at 50% 40%,#fffefa,{MINT})}}#mk-st{{position:absolute;inset:0;perspective:1800px}}#mk-card{{left:80px;top:690px;width:920px;height:900px;border:2px solid #e9a98c}}#mk-card img{{position:absolute;inset:0;height:900px}}
#mk-rip,#mk-fill{{position:absolute;left:198px;top:994px;width:0;height:0}}#mk-rip i,#mk-fill i{{position:absolute;border-radius:50%;left:-60px;top:-60px;width:120px;height:120px}}#mk-rip i{{border:8px solid #12876e}}#mk-fill i{{background:#16302c;left:-46px;top:-46px;width:92px;height:92px}}
#mk-fin{{position:absolute;left:0;top:0;width:88px;height:88px;border-radius:50%;background:rgba(18,135,110,.35);border:5px solid rgba(12,107,86,.7)}}''',
 '<div class="bg" id="mk-bg"></div><div id="mk-cam" class="bg">'+title('mk','സൗജന്യ','മോക്ക് ടെസ്റ്റുകൾ','Degree Level · Police Constable · LDC · LGS','Free mock tests')+
 '<div id="mk-st"><div class="card" id="mk-card"><img id="mk-a" src="assets/ui/q_a.png"><img id="mk-b" src="assets/ui/q_b.png"></div></div><div id="mk-rip"><i id="mk-r1"></i></div><div id="mk-fin"></div></div><div id="mk-fill" data-layout-ignore><i id="mk-f"></i></div>',
 tin('mk',28.95,29.45,30.0)+'''ft("#mk-bg",{opacity:0},{opacity:1},28.5,.14,"none");
ft("#mk-card",{opacity:0,y:760,rotateX:38,scale:.86},{opacity:1,y:0,rotateX:0,scale:1},28.6,.75,"expo.out");
ft("#mk-fin",{x:760,y:1560,opacity:0},{x:154,y:950,opacity:1},29.75,.55,"power3.inOut");ft("#mk-fin",{scale:1},{scale:.78,now:0},30.29,.08,"power2.in");ft("#mk-fin",{scale:.78,opacity:1},{scale:1.1,opacity:0,now:0},30.42,.25,"power2.out");
ft("#mk-b",{opacity:0},{opacity:1},30.37,.05,"none");ft("#mk-r1",{scale:.4,opacity:0},{scale:.41,opacity:1},30.36,.01,"none");ft("#mk-r1",{scale:.41,opacity:1},{scale:3.2,opacity:0,now:0},30.38,.6,"power2.out");
ft("#mk-cam",{scale:1,transformOrigin:"198px 994px"},{scale:1.07,now:0},30.37,1.7,"sine.inOut");
ft("#mk-f",{scale:0},{scale:.98},32.06,.06,"none");ft("#mk-f",{scale:.98},{scale:44,now:0},32.12,.36,"power3.in");'''))
# ------------------------------------------------------------------ 2  previous papers: real rows dealt onto a dark desk
yrs=[2021,2022,2023,2024,2025,2026];cues=[32.75,32.95,33.13,33.29,33.43,33.55];cl=['#db8468','#62a6af','#e2bb5e','#12876e','#a94e36','#f3c766'];h='';j=''
for i,(y,t,c) in enumerate(zip(yrs,cues,cl)):
    r=[-2.2,1.6,-1.2,2.0,-1.5,0][i]
    h+=f'<div class="card pr" id="pp-r{y}" style="top:{640+i*142}px;border-left:22px solid {c}"><img src="assets/ui/r{y}.png"></div>'
    j+=f'ft("#pp-r{y}",{{x:{900 if i%2 else -900},y:-420,rotation:{18 if i%2 else -18},scale:1.25}},{{x:0,y:0,rotation:{r},scale:1}},{t-.24},.27,"power2.in");ft("#pp-r{y}",{{y:0}},{{y:10,now:0,yoyo:true,repeat:1}},{t+.03},.06,"power1.out");ft("#pp-r{y}",{{x:0,y:0,rotation:{r}}},{{y:-2300,rotation:{r*4},now:0}},{35.52+.03*(5-i)},.3,"power3.in");\n'
hosts.append(scene('papers',32.45,35.95,TI+f'''#pp-bg{{background:radial-gradient(circle at 50% 55%,#23504a,#16302c 70%)}}.pr{{left:100px;width:880px;height:330px;padding:14px 0 0 26px}}.pr img{{width:800px}}#pp-st{{position:absolute;inset:0}}#pp-next{{background:linear-gradient({'#f8efdf'},#f6dfb4)}}''',
 '<div class="bg" id="pp-bg"></div>'+title('pp','മുൻവർഷ','ചോദ്യപേപ്പറുകൾ','17 Degree Level പേപ്പറുകൾ · 2021–2026','Previous papers, with the official keys',CREAM)+f'<div id="pp-st" data-layout-allow-overflow data-layout-allow-occlusion>{h}</div><div class="bg" id="pp-next" data-layout-ignore></div>',
 tin('pp',32.62,33.1,33.7)+j+'ft("#pp-st",{scale:1},{scale:1.035},33.6,1.9,"sine.inOut");ft(".ti",{y:0},{y:-900,now:0},35.55,.3,"power3.in");ft("#pp-next",{y:1930},{y:0},35.62,.33,"power3.inOut");',z=6))
# ------------------------------------------------------------------ 3  current affairs: scrolling edition, then the bilingual entry
hosts.append(scene('affairs',35.9,39.15,TI+f'''#ca-bg{{background:linear-gradient(#f8efdf,#f6dfb4)}}#ca-st{{position:absolute;inset:0;perspective:1700px}}#ca-l{{left:130px;top:650px;width:820px;height:1150px}}#ca-l img{{padding:0 20px}}#ca-h{{left:70px;top:905px;width:940px;height:850px;padding:22px 40px}}#ca-h img{{width:860px}}
.mk{{position:absolute;height:52px;background:rgba(243,199,102,.55);border-radius:10px;transform-origin:0 50%;mix-blend-mode:multiply}}#ca-dim{{position:absolute;inset:0;background:#f6dfb4}}''',
 '<div class="bg" id="ca-bg"></div>'+title('ca','കറന്റ്','അഫയേഴ്സ്','മലയാളത്തിലും ഇംഗ്ലീഷിലും','Current affairs, in both languages',INK,92,124)+
 '<div id="ca-st" data-layout-allow-overflow data-layout-allow-occlusion><div class="card" id="ca-l"><img id="ca-li" src="assets/ui/c_latest.png"></div><div id="ca-dim"></div><div class="card" id="ca-h"><img src="assets/ui/c_hand.png">'+''.join(f'<div class="mk" id="ca-m{i}" style="left:36px;top:{t}px;width:{w}px"></div>' for i,(t,w) in enumerate([(366,790),(439,760),(512,800),(585,130)]))+'</div></div>',
 tin('ca',35.95,36.35,36.9)+'''ft("#ca-l",{y:1300,rotateY:-26,rotateX:12},{y:0,rotateY:-9,rotateX:4},35.95,.6,"expo.out");ft("#ca-li",{y:0},{y:-480},36.3,1.3,"power2.inOut");ft("#ca-dim",{opacity:0},{opacity:.62},37.05,.3,"none");ft("#ca-l",{scale:1},{scale:.93,now:0},37.05,.4);
ft("#ca-h",{y:1150,rotation:7},{y:0,rotation:0},37.0,.42,"back.out(1.25)");'''+''.join(f'ft("#ca-m{i}",{{scaleX:0}},{{scaleX:1}},{37.5+i*.2},.22,"power1.inOut");' for i in range(4))+'''
ft("#ca-h",{scale:1},{scale:1.025,now:0},37.6,1.25,"sine.inOut");ft("#ca-st",{x:0},{x:-1250,now:0},38.86,.28,"power3.in");ft(".ti",{x:0},{x:-1250,now:0},38.86,.28,"power3.in");''',z=5))
# ------------------------------------------------------------------ 4  planner: a date goes in, days come out
h='';j=''
for i,(t,y) in enumerate(zip([40.2,40.5,40.78],[912,1215,1518])):
    h+=f'<div class="card dy" id="pl-d{i}" style="top:{y}px"><img src="assets/ui/t_d{i}.png"></div>';j+=f'ft("#pl-d{i}",{{y:-340,opacity:0,rotateX:-70}},{{y:0,opacity:1,rotateX:0}},{t-.2},.34,"back.out(1.2)");'
hosts.append(scene('planner',38.85,42.95,TI+f'''#pl-bg{{background:linear-gradient(#eaf4ee,#bfe0d4)}}#pl-st{{position:absolute;inset:0;perspective:1500px}}#pl-f{{left:90px;top:640px;width:900px;height:236px;padding:18px 26px}}.dy{{left:130px;width:820px;height:290px;padding:6px 34px;transform-origin:50% 0}}.dy img{{width:752px}}#pl-hd{{left:90px;top:640px;width:900px;height:236px;background:{DEEP};color:{CREAM};text-align:center;font:800 104px/236px Gab,Anek}}#pl-rg{{position:absolute;left:896px;top:758px;width:0;height:0}}#pl-rg i{{position:absolute;left:-60px;top:-60px;width:120px;height:120px;border-radius:50%;border:8px solid #12876e}}''',
 '<div id="pl-w" class="bg"><div class="bg" id="pl-bg"></div>'+title('pl','നിങ്ങൾക്കായൊരു','പഠന ടൈംടേബിൾ','പരീക്ഷാ തീയതി നൽകൂ, ദിവസവും പ്ലാൻ നേടൂ','Your exam date in, a daily plan out')+f'<div id="pl-st" data-layout-allow-occlusion><div class="card" id="pl-f"><img src="assets/ui/t_form.png"></div><div class="card" id="pl-hd">88 ദിവസം</div>{h}</div><div id="pl-rg"><i id="pl-r"></i></div></div>',
 'ft("#pl-w",{x:1080},{x:0},38.86,.3,"power3.out");'+tin('pl',39.32,39.75,40.6)+'''ft("#pl-f",{y:80,opacity:0,scale:.92},{y:0,opacity:1,scale:1},39.05,.35);ft("#pl-r",{scale:.4,opacity:0},{scale:.41,opacity:1},39.75,.01,"none");ft("#pl-r",{scale:.41,opacity:1},{scale:2.6,opacity:0,now:0},39.77,.5,"power2.out");
ft("#pl-f",{rotateX:0},{rotateX:90,now:0},39.86,.13,"power2.in");ft("#pl-f",{opacity:1},{opacity:0,now:0},39.98,.01,"none");ft("#pl-hd",{opacity:0},{opacity:1},39.98,.01,"none");ft("#pl-hd",{rotateX:-90},{rotateX:0},39.99,.24,"back.out(1.6)");'''+j+'''ft("#pl-st",{scale:1,transformOrigin:"540px 640px"},{scale:1.03,now:0},40.9,1.7,"sine.inOut");ft("#pl-st",{scale:1.03,y:0,transformOrigin:"540px 1100px"},{scale:.3,y:200,opacity:0,transformOrigin:"540px 1100px",now:0},42.62,.3,"power3.in");''',z=6))
# ------------------------------------------------------------------ 5  all in one place: the four cards drop into one phone
mini=[('q_b',-1,1),('r2026',1,1),('c_hand',-1,-1),('t_d0',1,-1)];h='';j=''
for i,(f,x,y) in enumerate(mini):
    h+=f'<div class="card mi" id="al-m{i}" style="left:{40 if x<0 else 620}px;top:{720 if y>0 else 1370}px"><img src="assets/ui/{f}.png"></div>'
    j+=f'ft("#al-m{i}",{{x:{x*700},opacity:1,rotation:{x*14}}},{{x:0,rotation:{x*y*-5}}},{42.95+i*.05},.3,"back.out(1.2)");ft("#al-m{i}",{{x:0,y:0,scale:1,opacity:1}},{{x:{-x*290},y:{y*300},scale:.1,opacity:0,now:0}},{43.6+i*.12},.26,"power3.in");'
hosts.append(scene('together',42.85,45.65,TI+f'''#al-bg{{background:linear-gradient(#bfe0d4,#eaf4ee 60%,#f8efdf)}}.mi{{width:420px;max-height:360px;padding:14px;z-index:3}}#al-ph{{position:absolute;left:290px;top:740px;width:500px;height:1026px;border-radius:70px;background:#10201f;padding:20px;box-shadow:0 50px 100px rgba(18,52,48,.35);z-index:4}}#al-ph img{{width:460px;height:986px;object-fit:cover;object-position:top;border-radius:52px;display:block}}
#al-n{{position:absolute;left:540px;top:1253px;width:0;height:0;z-index:9}}#al-n i{{position:absolute;left:-60px;top:-60px;width:120px;height:120px;border-radius:50%;background:#0c2530}}.g5{{position:absolute;left:540px;top:1253px;width:0;height:0;z-index:2}}.g5 i{{position:absolute;left:-520px;top:-520px;width:1040px;height:1040px;border-radius:50%;background:radial-gradient(circle,rgba(243,199,102,.75),rgba(243,199,102,0) 65%)}}''',
 '<div class="bg" id="al-bg"></div>'+title('al','എല്ലാം','ഒരിടത്ത്','aaddlinsacademy.in','All in one place',INK,100,150)+f'<div class="g5" data-layout-ignore><i id="al-g"></i></div><div data-layout-allow-occlusion>{h}</div><div id="al-ph"><img src="assets/ui/home.png"></div><div id="al-n" data-layout-ignore><i id="al-i"></i></div>',
 tin('al',43.1,43.45,44.1)+'''ft("#al-bg",{opacity:0},{opacity:1},42.85,.08,"none");ft("#al-ph",{scale:.7,y:260,opacity:0},{scale:1,y:0,opacity:1},42.9,.42,"expo.out");'''+j+'''ft("#al-g",{scale:.3,opacity:0},{scale:1,opacity:1},44.15,.35);ft("#al-ph",{scale:1},{scale:1.05,now:0},44.17,.12,"power2.out");ft("#al-ph",{scale:1.05},{scale:1,now:0},44.3,.35,"power2.out");ft("#al-ph",{scale:1},{scale:1.04,now:0},44.66,1,"sine.in");ft("#al-i",{scale:0},{scale:21},45.25,.38,"power3.in");''',z=7))
# ------------------------------------------------------------------ 6  the wrong answer leaves; the windows bring it back (3D plate behind)
hosts.append(scene('wrong',45.6,47.35,TI+'''#wr-st{position:absolute;inset:0;perspective:1600px}#wr-card{left:90px;top:560px;width:900px;height:881px}#wr-card img{position:absolute;inset:0;height:881px}#wr-row{position:absolute;left:40px;top:222px;width:820px;height:148px;border-radius:22px;border:7px solid #c4573c;background:rgba(219,132,104,.18)}#wr-x{position:absolute;left:716px;top:246px;width:100px;height:100px;color:#c4573c;font:800 96px/100px Gab;text-align:center}#wr-bg{position:absolute;inset:0;background:#0c2530}''',
 '<div id="wr-bg"></div><div id="wr-st" data-layout-allow-overflow><div class="card" id="wr-card"><img src="assets/ui/w_a.png"><img id="wr-b" src="assets/ui/w_b.png"><div id="wr-row"></div><div id="wr-x">✕</div></div></div>',
 '''ft("#wr-bg",{opacity:1},{opacity:0},45.62,.35,"none");ft("#wr-card",{y:900,rotateX:30,scale:.85,opacity:0},{y:0,rotateX:0,scale:1,opacity:1},45.62,.5,"expo.out");ft("#wr-b",{opacity:0},{opacity:1},46.36,.05,"none");ft("#wr-row",{opacity:0},{opacity:1},46.5,.1,"none");ft("#wr-x",{scale:0},{scale:1},46.52,.2,"back.out(2.5)");
ft("#wr-card",{x:0},{x:16,now:0,yoyo:true,repeat:3},46.5,.05,"sine.inOut");ft("#wr-card",{y:0,rotation:0,scale:1},{y:-1500,rotation:-16,scale:.55,now:0},46.8,.42,"power3.in");''',z=6))
# ------------------------------------------------------------------ 7  end card: everything shown so far gathers around the mark, one card per note of the sonic logo
tgs=min(fit('പഠിക്കാം, എളുപ്പത്തിൽ.',88,860),88);cts=fit('ഇന്ന് തന്നെ പഠനം ആരംഭിക്കൂ',58,670)
cards=[('q_b',40,1330,330,-7,-900,500),('r2026',710,1420,340,6,900,500),('c_hand',380,1470,330,-1,0,900),('t_d0',-50,120,330,-9,-700,-600),('w_b',800,70,300,9,700,-600)]
h='';j=''
for i,(f,x,y,w,r,dx,dy) in enumerate(cards):
    t=59.65+i*.16
    h+=f'<div class="card ec" id="ec-c{i}" style="left:{x}px;top:{y}px;width:{w}px;padding:12px"><img src="assets/ui/{f}.png"></div>'
    j+=f'ft("#ec-c{i}",{{x:{dx},y:{dy},rotation:{r*4},scale:1.3}},{{x:0,y:0,rotation:{r},scale:1}},{t-.3},.34,"back.out(1.15)");ft("#ec-c{i}",{{opacity:1}},{{opacity:.82,now:0}},60.75,.3,"none");ft("#ec-c{i}",{{x:0,y:0}},{{x:{(-1 if x<300 else 1 if x>600 else 0)*14},y:{-16 if y<900 else 16},now:0}},60.8,8.7,"sine.inOut");'
nm=''.join(f'<span id="ec-n{i}">{c if c!=" " else "&nbsp;"}</span>' for i,c in enumerate('AADDLIN’S ACADEMY'))
hosts.append(scene('endcard',58.4,69.6,TI+f'''#ec-sun{{position:absolute;left:682px;top:735px;width:0;height:0}}#ec-sun i{{position:absolute;left:-150px;top:-150px;width:300px;height:300px;border-radius:50%;background:{CORAL}}}#ec-bg{{background:radial-gradient(circle at 50% 36%,#fffefa 0,#eaf4ee 58%,#cfe6df 100%)}}
#ec-gl{{position:absolute;left:140px;top:36px;width:800px;height:800px;border-radius:50%;background:radial-gradient(circle,rgba(243,199,102,.6),rgba(243,199,102,0) 65%)}}#ec-logo{{position:absolute;left:408px;top:304px;width:264px;height:264px}}.ec{{border-radius:24px}}
#ec-name{{position:absolute;left:0;top:584px;width:1080px;text-align:center;font:800 92px/1.2 Gab;color:{INK};white-space:nowrap}}#ec-name span{{display:inline-block}}.tg{{position:absolute;left:0;width:1080px;text-align:center;font:800 {tgs}px/1.25 Anek,Gab;color:{MADDER};white-space:nowrap}}.tg span{{display:inline-block}}
#ec-url{{position:absolute;left:0;top:960px;width:1080px;text-align:center;font:800 70px/1.2 Gab;color:{DEEP}}}#ec-cta{{position:absolute;left:150px;top:1060px;width:780px;height:134px;border-radius:67px;background:{DEEP};color:{CREAM};text-align:center;font:700 {cts}px/140px Anek,Gab;white-space:nowrap}}#ec-sw{{position:absolute;inset:0;border-radius:67px;overflow:hidden}}#ec-sh{{position:absolute;left:0;top:0;width:120px;height:134px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.45),rgba(255,255,255,0))}}#ec-sub{{position:absolute;left:0;top:1206px;width:1080px;text-align:center;font:600 34px/1.3 Fig,Anek;color:#41635c}}.ee{{display:var(--en);position:absolute;left:0;top:916px;width:1080px;text-align:center;font:600 36px/1.1 Fig;color:#41635c}}''',
 f'<div class="bg" id="ec-bg"></div><div id="ec-sun" data-layout-ignore><i id="ec-s"></i></div><div id="ec-cr" class="bg" data-layout-allow-overflow data-layout-allow-occlusion>{h}</div><div id="ec-gl" data-layout-ignore></div><img id="ec-logo" src="assets/logo.svg"><div id="ec-name">{nm}</div><div class="tg" style="top:700px"><span id="ec-t1">പഠിക്കാം,</span> <span id="ec-t2">എളുപ്പത്തിൽ.</span></div><div class="tg" style="top:804px"><span id="ec-t3">ജയിക്കാം,</span> <span id="ec-t4">ഉറപ്പോടെ.</span></div><div class="ee" id="ec-en">Learn with ease. Win with confidence.</div><div id="ec-url">aaddlinsacademy.in</div><div id="ec-cta">ഇന്ന് തന്നെ പഠനം ആരംഭിക്കൂ<div id="ec-sw" data-layout-ignore><div id="ec-sh"></div></div></div><div id="ec-sub">സൗജന്യ മോക്ക് ടെസ്റ്റുകൾ · ലോഗിൻ നിർബന്ധമില്ല</div>',
 '''ft("#ec-s",{scale:0},{scale:1},58.4,.12,"none");ft("#ec-s",{scale:1},{scale:11.5,now:0},58.52,.4,"power3.in");ft("#ec-bg",{opacity:0},{opacity:1},58.92,.01,"none");ft("#ec-s",{x:0,y:0,scale:11.5},{x:-142,y:-299,scale:.86,now:0},58.95,.6,"expo.out");ft("#ec-s",{opacity:1},{opacity:0,now:0},60.72,.08,"none");
'''+j+'''ft("#ec-cr",{scale:1.08,rotation:1.2},{scale:1,rotation:0},58.95,1.8,"power2.out");ft("#ec-logo",{scale:1.9,opacity:0,rotation:-14},{scale:1,opacity:1,rotation:0},60.5,.27,"power3.in");ft("#ec-logo",{scale:1},{scale:1.05,now:0,yoyo:true,repeat:1},60.78,.1,"power1.out");ft("#ec-gl",{scale:.2,opacity:0},{scale:1,opacity:1},60.76,.4);ft("#ec-gl",{scale:1,opacity:1},{scale:1.12,opacity:.55,now:0},61.3,8.2,"sine.inOut");
'''+''.join(f'ft("#ec-n{i}",{{opacity:0,y:36}},{{opacity:1,y:0}},{60.82+i*.03:.2f},.24);' for i in range(17))+'''
ft("#ec-t1",{opacity:0,y:40},{opacity:1,y:0},62.4,.28);ft("#ec-t2",{opacity:0,y:40,scale:.9},{opacity:1,y:0,scale:1},63.25,.32,"back.out(1.6)");ft("#ec-t3",{opacity:0,y:40},{opacity:1,y:0},64.32,.28);ft("#ec-t4",{opacity:0,y:40,scale:.9},{opacity:1,y:0,scale:1},65.24,.32,"back.out(1.6)");ft("#ec-en",{opacity:0},{opacity:1},64.4,.4,"none");
ft("#ec-url",{opacity:0,y:24},{opacity:1,y:0},65.85,.35);ft("#ec-cta",{opacity:0,scale:.7},{opacity:1,scale:1},66.3,.34,"back.out(1.8)");ft("#ec-sub",{opacity:0},{opacity:1},66.8,.4,"none");ft("#ec-sh",{x:-140},{x:800},67.1,.8,"power1.inOut");ft("#ec-cta",{scale:1},{scale:1.035,now:0,yoyo:true,repeat:1},68.1,.28,"sine.inOut");''',z=8))
# ------------------------------------------------------------------ root
root=f'''<!doctype html>
<html lang="ml" data-resolution="portrait" data-composition-variables='[{{"id":"en","type":"enum","label":"English lines","default":"none","options":[{{"value":"none","label":"Off"}},{{"value":"block","label":"On"}}]}},{{"id":"mlsub","type":"enum","label":"Malayalam sub-lines","default":"block","options":[{{"value":"none","label":"Off"}},{{"value":"block","label":"On"}}]}}]'>
<head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:Anek;src:url('assets/fonts/anek-malayalam.woff2');font-weight:100 800}}
@font-face{{font-family:Gab;src:url('assets/fonts/gabarito.woff2');font-weight:400 900}}
@font-face{{font-family:Fig;src:url('assets/fonts/figtree.woff2');font-weight:300 900}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#07141b}}
#main{{position:relative;width:1080px;height:1920px;overflow:hidden}}#plates{{position:absolute;inset:0;z-index:1}}#plates video{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
#scrim{{position:absolute;inset:0;z-index:2;opacity:0;background:linear-gradient(rgba(5,20,27,.86) 0,rgba(5,20,27,.72) 400px,rgba(5,20,27,.34) 640px,rgba(5,20,27,0) 860px)}}#dip{{opacity:0;position:absolute;inset:0;z-index:3;background:#07141b}}#warm{{opacity:0;position:absolute;inset:0;z-index:3;background:#ffe2b8}}
</style></head><body>
<div id="main" data-composition-id="main" data-start="0" data-duration="69.6" data-width="1080" data-height="1920">
<div id="plates" data-layout-allow-overflow><video id="plate-a" class="clip" src="assets/plate_a.mp4" muted playsinline data-start="0" data-duration="28.6" data-track-index="0"></video><video id="plate-b" class="clip" src="assets/plate_b.mp4" muted playsinline data-start="45.6" data-duration="13.3" data-track-index="0"></video></div>
<div id="scrim" data-layout-ignore></div><div id="dip" data-layout-ignore></div><div id="warm" data-layout-ignore></div>
{chr(10).join(hosts)}
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="69.6" data-track-index="1" data-volume="1"></audio>
</div>
<script>
const tl=gsap.timeline({{paused:true}}),P="#plates",ft=(q,a,b,at,d,ease)=>tl.fromTo(q,a,{{...b,duration:d,ease,immediateRender:false}},at);
tl.set(P,{{scale:1,x:0,y:0,rotation:0,transformOrigin:"540px 960px"}},0);gsap.set("#scrim",{{opacity:1}});
// pencil lands: a small knock on the picture
ft(P,{{y:0}},{{y:14,yoyo:true,repeat:1}},2.16,.05,"power2.out");ft(P,{{scale:1.03}},{{scale:1}},2.13,.3,"power2.out");
// whip into the bus
ft(P,{{x:0,scale:1,filter:"blur(0px)"}},{{x:-190,scale:1.36,filter:"blur(14px)"}},4.55,.15,"power2.in");ft(P,{{x:190,scale:1.36,filter:"blur(14px)"}},{{x:0,scale:1,filter:"blur(0px)"}},4.7,.28,"power3.out");
// step back from one window to the row of windows
ft(P,{{scale:1.18,transformOrigin:"540px 900px"}},{{scale:1}},9.6,.45,"power3.out");
// push at the clock as the hours run out, then drop to the one lit house
ft(P,{{scale:1,transformOrigin:"540px 1370px"}},{{scale:1.5,filter:"blur(8px)"}},15.95,.25,"power3.in");ft(P,{{scale:1.12,transformOrigin:"540px 1370px",filter:"blur(8px)"}},{{scale:1,filter:"blur(0px)"}},16.2,.3,"power3.out");
// the first paper covers the lens
ft(P,{{scale:1.12,transformOrigin:"540px 960px"}},{{scale:1}},18.3,.35,"power3.out");
ft("#dip",{{opacity:0}},{{opacity:1}},21.68,.21,"power1.in");ft("#dip",{{opacity:1}},{{opacity:0}},21.92,.5,"power1.out");
ft("#dip",{{opacity:0}},{{opacity:.9}},26.24,.15,"power1.in");ft("#dip",{{opacity:.9}},{{opacity:0}},26.42,.3,"power1.out");
ft("#scrim",{{opacity:1}},{{opacity:0}},26.2,.2,"none");
// into the phone
ft(P,{{scale:1,rotation:0,transformOrigin:"540px 960px"}},{{scale:2.7,rotation:-14}},28.12,.46,"power3.in");tl.set(P,{{scale:1,rotation:0}},28.62);
tl.set("#scrim",{{opacity:.0}},45);ft("#scrim",{{opacity:0}},{{opacity:.55}},46.0,.2,"none");
ft("#warm",{{opacity:0}},{{opacity:.85}},50.6,.19,"power1.in");ft("#warm",{{opacity:.85}},{{opacity:0}},50.8,.45,"power1.out");tl.set("#scrim",{{opacity:.95}},50.8);
ft("#warm",{{opacity:0}},{{opacity:.8}},53.72,.17,"power1.in");tl.set("#scrim",{{opacity:0}},53.88);ft("#warm",{{opacity:.8}},{{opacity:0}},53.9,.4,"power1.out");
tl.set({{}},{{}},69.6);window.__timelines["main"]=tl;
</script></body></html>'''
open('index.html','w').write(root)
json.dump(sorted(set(LINES)),open('lines.json','w'),ensure_ascii=False)
print(len(hosts),'scenes')

# ------------------------------------------------------------------ subtitle files
X=[[28.95,31.0,'സൗജന്യ മോക്ക് ടെസ്റ്റുകൾ.','Free mock tests.'],[32.65,34.7,'മുൻവർഷ ചോദ്യപേപ്പറുകൾ.','Previous question papers.'],[36.05,37.8,'കറന്റ് അഫയേഴ്സ്.','Current affairs.'],[39.3,41.7,'നിങ്ങൾക്കായൊരു പഠന ടൈംടേബിൾ.','A study timetable made for you.'],[43.1,44.6,'എല്ലാം ഒരിടത്ത്.','All in one place.'],[60.75,62.2,'ആഡ്‌ലിൻസ് അക്കാദമി.','Aaddlin’s Academy.'],[62.35,64.1,'പഠിക്കാം, എളുപ്പത്തിൽ.','Learn with ease.'],[64.2,66.1,'ജയിക്കാം, ഉറപ്പോടെ.','Win with confidence.'],[66.3,69.4,'ഇന്ന് തന്നെ പഠനം ആരംഭിക്കൂ.','Start learning today.']]
X=sorted([[max(s,.1),e,' '.join(w.lstrip('*') for _,ws in L for w,_ in ws),en] for s,e,_,_,en,L in G]+X)
f=lambda t:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02},{int(round(t%1*1000)):03}'
for k,l in((2,'ml'),(3,'en')):open(f'../../03_Scripts/subtitles/B2_Extended_Reel_70s_{l}.srt','w').write('\n'.join(f'{i}\n{f(x[0])} --> {f(x[1])}\n{x[k]}\n' for i,x in enumerate(X,1)))
