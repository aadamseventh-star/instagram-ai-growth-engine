const M=cv(),T={},E={};TL.forEach(x=>{T[x.id]=x.start;E[x.id]=x.end});
const PH=(id,k)=>{const x=TL.find(q=>q.id==id),w=x.text.split(' ');let n=0;for(let i=0;i<w.length;i++){if(n==k)return x.words[i][0];if(/[.…?]$/.test(w[i]))n++}return x.end};
const DUR=E['30']+3.0;
const sky=(c,...st)=>{c.fillStyle=lg(c,0,0,0,H,...st);c.fillRect(0,0,W,H)};
// ---- botanical + set pieces
function palm(c,x,y,h,lean,col,seed=1,sway=0,n=11){const tx=x+lean+sway*18,ty=y-h;P(c,[[x-h*.022,y],[x+lean*.2,y-h*.5,tx-h*.01,ty],[tx+h*.012,ty],[x+lean*.2+h*.03,y-h*.5,x+h*.026,y]],col);const r=rng(seed);
  for(let i=0;i<n;i++){const a=-Math.PI*1.12+Math.PI*1.24*i/(n-1)+(r()-.5)*.16,l=h*(.36+r()*.1),dr=l*.42,ex=tx+Math.cos(a)*l+sway*26,ey=ty+Math.sin(a)*l*.6+dr,mx=tx+Math.cos(a)*l*.55+sway*10,my=ty+Math.sin(a)*l*.72-l*.08;
    S(c,[[tx,ty],[mx,my,ex,ey]],col,h*.009);for(let k=2;k<17;k++){const u=k/17,X=(1-u)*(1-u)*tx+2*u*(1-u)*mx+u*u*ex,Y=(1-u)*(1-u)*ty+2*u*(1-u)*my+u*u*ey,q=l*.23*Math.sin(u*Math.PI*.9+.2);S(c,[[X,Y],[X-q*.25,Y+q]],col,h*.007);S(c,[[X,Y],[X+q*.35,Y+q*.85]],col,h*.006)}}}
function banana(c,x,y,s,col,lt,sway=0){for(let i=0;i<6;i++){const a=-2.6+i*.42,l=s*(1+.2*Math.sin(i*2)),ex=x+Math.cos(a)*l+sway*12,ey=y+Math.sin(a)*l*.9+l*.22,mx=x+Math.cos(a)*l*.5,my=y+Math.sin(a)*l*1.05;P(c,[[x,y],[mx-l*.2,my-l*.05,ex,ey],[mx+l*.24,my+l*.26,x,y]],i%2?col:mix(col,lt,.4));S(c,[[x,y],[mx,my+l*.06,ex,ey]],lt,s*.018)}}
function road(name,pal){return layer('road'+name,c=>{sky(c,[0,pal[0]],[.38,pal[1]],[.5,pal[2]],[1,pal[3]]);const r=rng(4);
  c.filter='blur(30px)';for(let i=0;i<14;i++){c.fillStyle=rgba(i%2?pal[1]:pal[0],.5);c.beginPath();c.ellipse(r()*W,r()*640,260+r()*200,60+r()*70,0,0,TAU);c.fill()}
  c.fillStyle=rgba(pal[4],.75);c.beginPath();c.ellipse(540,860,330,210,0,0,TAU);c.fill();c.filter='none';
  for(let i=0;i<26;i++){const x=i*46-40;c.fillStyle=mix(pal[2],pal[5],.35);c.beginPath();c.ellipse(x,930-r()*50,70,70+r()*60,0,0,TAU);c.fill()}
  for(const [x,h,l] of [[90,560,50],[220,440,-20],[330,330,10],[780,350,20],[890,470,-30],[1010,600,-60]])palm(c,x,985,h,l,mix(pal[2],pal[5],.62),x);
  // paddy
  P(c,[[0,960],[W,960],[W,1300],[0,1300]],mix(pal[2],pal[5],.5));for(let i=0;i<900;i++){const y=970+r()*620,x=r()*W;S(c,[[x,y],[x+6,y-14-(y-960)*.07]],mix(pal[5],pal[2],r()*.6),2+(y-960)*.006)}
  P(c,[[492,960],[588,960],[1000,1920],[80,1920]],lg(c,0,960,0,1920,[0,mix(pal[4],pal[2],.4)],[.35,mix(pal[2],pal[3],.4)],[1,mix(pal[3],'#04060c',.25)]));
  c.filter='blur(9px)';for(let i=0;i<26;i++){const y=1000+r()*r()*880,k=(y-960)/960;c.fillStyle=rgba(pal[4],.18+.3*(1-k));c.beginPath();c.ellipse(540+(r()-.5)*(100+k*760),y,20+k*130,3+k*15,0,0,TAU);c.fill()}c.filter='none'})}
const COLD=['#1d2f45','#3a536b','#6f8a9c','#1a2836','#b9cbd2','#16302f'],WARM=['#46546b','#9a8580','#e0b48c','#3a3a40','#ffe2b4','#2c4433'];
const palmS=i=>layer('ps'+i,c=>palm(c,540,1400,820,40+i*14,'#3d4c49',i+3,0),{raw:1,h:1500});
const nearfol=(col='#0b1a1c')=>layer('nf'+col,c=>{banana(c,-30,1760,430,col,mix(col,'#5d8a72',.35));banana(c,1120,1800,400,col,mix(col,'#5d8a72',.35))});
function room(night){return layer('room'+night,c=>{const w1=night?'#2b3a50':'#6d6a66',w2=night?'#141d2e':'#3b3a40';c.fillStyle=lg(c,0,0,W,H*.8,[0,w1],[1,w2]);c.fillRect(0,0,W,H);const r=rng(8);
  c.filter='blur(24px)';for(let i=0;i<22;i++){c.fillStyle=rgba(i%2?'#0b1220':'#8fa3b5',.07);c.beginPath();c.ellipse(r()*W,r()*1500,140+r()*160,90+r()*140,0,0,TAU);c.fill()}c.filter='none';
  P(c,[[0,1540],[W,1540],[W,H],[0,H]],lg(c,0,1540,0,H,[0,'#4a2322'],[1,'#1d0f14']));P(c,[[0,1516],[W,1516],[W,1546],[0,1546]],'#221a20')})}
function windowL(c,t,x,y,w,h,light='#9fc0d8',o={}){c.save();c.beginPath();c.rect(x,y,w,h);c.clip();c.fillStyle=lg(c,0,y,0,y+h,[0,mix(light,'#2a4560',.35)],[.7,light],[1,mix(light,'#1b3638',.6)]);c.fillRect(x,y,w,h);
  palm(c,x+w*.75,y+h+60,h*.9,-20,'#29474f',3,wob(t,.3));banana(c,x+w*.1,y+h+10,w*.55,'#1f3c3c','#4b7468',wob(t,.7)*2);
  const r=rng(6);for(let i=0;i<34;i++){const p=(t*(1.4+r())+r()*3)%1,X=x+r()*w,l=40+r()*50;S(c,[[X,y+p*(h+80)-60],[X-6,y+p*(h+80)-60+l]],'rgba(225,238,248,.35)',2)}
  c.restore();const f='#2c1a16';for(let i=1;i<6;i++)S(c,[[x+w*i/6,y],[x+w*i/6,y+h]],'#1a1215',9);S(c,[[x,y+h*.42],[x+w,y+h*.42]],'#1a1215',12);c.strokeStyle=f;c.lineWidth=30;c.strokeRect(x-8,y-8,w+16,h+16);c.strokeStyle='#5b3629';c.lineWidth=6;c.strokeRect(x-20,y-20,w+40,h+40)}
// illegible scribble-shadows: the word is never shown
function scrawl(c,x,y,s,seed,col,prog=1,w=7){const r=rng(seed);c.save();c.translate(x,y);c.rotate((r()-.5)*.35);c.scale(s,s);c.strokeStyle=col;c.lineWidth=w;c.beginPath();let X=-120;c.moveTo(X,0);const n=Math.floor(13*prog);for(let i=0;i<n;i++){const a=r()*46+12,d=r()<.5?-1:1;c.bezierCurveTo(X-14,-a*d,X+34,-a,X+20,a*.3*d);c.bezierCurveTo(X+4,a,X+30,a*.5,X+22,-4+r()*8);X+=20}c.stroke();c.restore()}
// dark whisperers
function sil(c,x,y,s,col,o={}){c.save();c.translate(x,y);c.scale(s*(o.flip?-1:1),s);P(c,[[-190,520],[-200,300,-130,230,-52,206],[-50,150],[-120,90,-128,-40,-92,-110],[-50,-190,72,-190,104,-96],[116,-60],[112,-30],[142,14],[116,26],[122,52],[108,64],[112,96,96,120,52,122],[52,206],[150,236,196,310,200,520]],col);
  if(o.girl){for(let i=0;i<8;i++){c.fillStyle=col;c.beginPath();c.ellipse(-112-i*2,40+i*30,20,21,0,0,TAU);c.fill()}}
  if(o.hand){c.save();c.translate(128,58);P(c,[[-16,60],[-22,-20,-6,-66,6,-70],[18,-70,18,-40,16,-20],[34,-36,44,-20,34,10],[30,50,10,150,-50,260],[-100,260],[-60,160,-30,120,-16,60]],mix(col,'#5d7690',.25));c.restore()}
  if(o.eye){c.fillStyle=rgba('#dfeaf2',o.eye);c.beginPath();c.ellipse(66,-22,13,5,-.1,0,TAU);c.fill();c.fillStyle='#05070c';c.beginPath();c.arc(70,-22,4.5,0,TAU);c.fill()}
  c.restore()}
// a drawn hand: palm at 0,0, fingers up; curl 0..1
function hand(c,x,y,s,rot,curl,col,sleeve,flip){c.save();c.translate(x,y);c.rotate(rot);c.scale(flip?-s:s,s);const dk=mix(col,'#3a1812',.45),g=lg(c,-60,0,60,0,[0,mix(col,'#ffd2a0',.25)],[1,mix(col,'#4a2016',.4)]);
  P(c,[[-44,70],[-40,180,-50,300,-56,420],[60,420],[50,300,38,180,42,70]],g);if(sleeve)P(c,[[-66,230],[-90,460,-130,900,-150,1500],[150,1500],[130,900,92,460,64,230],[0,250,-66,230]],sleeve);
  for(let i=0;i<4;i++){const a=(-.2+i*.13),L=[84,98,92,72][i],bx=-36+i*24,by=-26+Math.abs(i-1.4)*7,k1=1-curl*.55,ex=bx+Math.sin(a)*L*.55,ey=by-Math.cos(a)*L*.55*k1,fx=ex+Math.sin(a)*L*.5*(1-curl),fy=ey-Math.cos(a)*L*.5*(1-curl*1.8);S(c,[[bx,by+18],[ex,ey],[fx,fy]],dk,28-(i==3?5:0));S(c,[[bx,by+18],[ex,ey],[fx,fy]],mix(col,'#ffd2a0',.12),23-(i==3?5:0));c.fillStyle=rgba('#f2c3a4',.75);c.beginPath();c.ellipse(fx,fy-3,6,8,a,0,TAU);c.fill()}
  P(c,[[-50,-22],[-60,40,-50,84,-40,96],[40,96],[54,60,54,0,46,-24],[20,-44,-30,-44,-50,-22]],g);
  S(c,[[-40,50],[-84,20],[-78-curl*-40,-34+curl*20]],dk,31);S(c,[[-40,50],[-84,20],[-78-curl*-40,-34+curl*20]],mix(col,'#ffd2a0',.12),26);
  c.restore()}
// school
const school=()=>layer('school',c=>{sky(c,[0,'#33485c'],[.4,'#70899a'],[.6,'#8fa3a8'],[1,'#26323a']);const r=rng(2);c.filter='blur(34px)';for(let i=0;i<12;i++){c.fillStyle=rgba(i%2?'#23364a':'#a2b4bb',.45);c.beginPath();c.ellipse(r()*W,r()*560,280,70,0,0,TAU);c.fill()}c.filter='none';
  palm(c,150,1010,620,40,'#2c4a4e',5);palm(c,960,1010,700,-60,'#2c4a4e',8);
  P(c,[[90,720],[230,560],[900,560],[1040,720]],'#7a3d34');for(let i=0;i<13;i++)S(c,[[250+i*50,566],[120+i*72,716]],'rgba(40,14,16,.35)',5);P(c,[[60,716],[1060,716],[1060,742],[60,742]],'#3e2325');
  P(c,[[110,742],[1010,742],[1010,1010],[110,1010]],'#c9c3ad');P(c,[[110,930],[1010,930],[1010,1010],[110,1010]],'#7f5a4a');
  for(let i=0;i<5;i++){const x=150+i*178;P(c,[[x,800],[x+60,752,x+120,800],[x+120,1010],[x,1010]],'#3a4650');P(c,[[x-22,742],[x-4,742],[x-4,1010],[x-22,1010]],'#e4decb')}
  P(c,[[0,1010],[W,1010],[W,H],[0,H]],lg(c,0,1010,0,H,[0,'#6b5a4c'],[.4,'#4a4440'],[1,'#1f242a']));c.filter='blur(8px)';for(let i=0;i<30;i++){const y=1040+r()*820,k=(y-1000)/900;c.fillStyle=rgba('#b9cad0',.28);c.beginPath();c.ellipse(r()*W,y,50+k*120,5+k*14,0,0,TAU);c.fill()}c.filter='none'});
const tree=()=>layer('tree',c=>{P(c,[[790,1330],[830,1000,800,700,840,420],[960,420],[930,700,960,1000,1010,1330]],lg(c,790,0,1000,0,[0,'#4a4038'],[1,'#1d1a1c']));const r=rng(5);for(let i=0;i<130;i++){c.fillStyle=mix('#1c3a30','#4f7a58',r()*.8);c.beginPath();c.ellipse(560+r()*600,120+r()*430,40+r()*50,20+r()*26,r()*3,0,TAU);c.fill()}});
const corridor=()=>layer('corr',c=>{c.fillStyle='#4e5d68';c.fillRect(0,0,W,H);const vx=560,vy=760;P(c,[[0,0],[W,0],[vx+90,vy-150],[vx-90,vy-150]],lg(c,0,0,0,620,[0,'#2a2022'],[1,'#54413a']));for(let i=0;i<8;i++){const u=1-Math.pow(.62,i);S(c,[[lerp(0,vx-90,u),lerp(0,vy-150,u)],[lerp(W,vx+90,u),lerp(0,vy-150,u)]],'#1b1417',26*(1-u)+3)}
  P(c,[[W,0],[W,H],[vx+90,vy+150],[vx+90,vy-150]],lg(c,W,0,vx,0,[0,'#6f7468'],[1,'#a9ab98']));P(c,[[W,1330],[W,H],[vx+90,vy+150],[vx+90,vy+70]],'#5d4038');
  for(let i=0;i<3;i++){const u0=[.1,.45,.68][i],u1=[.32,.58,.77][i],X=u=>lerp(W,vx+90,u),yt=u=>lerp(330,vy-90,u),yb=u=>lerp(1870,vy+146,u);P(c,[[X(u0),yt(u0)],[X(u1),yt(u1)],[X(u1),yb(u1)],[X(u0),yb(u0)]],'#2f2527')}
  P(c,[[0,0],[vx-90,vy-150],[vx-90,vy+150],[0,H]],'#a8bcc6');for(let i=0;i<30;i++){const r=rng(i);c.fillStyle=mix('#5f8a7a','#9cb6b8',r());c.beginPath();c.ellipse(r()*460,820+r()*330-r()*150,60,40,0,0,TAU);c.fill()}palm(c,120,1200,640,60,'#5a7f7c',4);
  P(c,[[0,1500],[vx-90,vy+96],[vx-90,vy+150],[0,H]],'#7f8b85');
  P(c,[[0,H],[W,H],[vx+90,vy+150],[vx-90,vy+150]],lg(c,0,H,0,vy+150,[0,'#5a2b28'],[.6,'#8a4d42'],[1,'#b58a78']));c.filter='blur(16px)';for(let i=0;i<5;i++){const u=1-Math.pow(.6,i+.6);P(c,[[lerp(0,vx-90,u),lerp(H,vy+150,u)],[lerp(W*.8,vx+60,u),lerp(H,vy+150,u)],[lerp(W*.8,vx+60,u+.05),lerp(H,vy+150,u+.05)],[lerp(0,vx-90,u+.05),lerp(H,vy+150,u+.05)]],'rgba(214,232,240,.3)')}c.filter='none';
  for(let i=0;i<5;i++){const u=1-Math.pow(.58,i),x=lerp(-10,vx-90,u),k=1-u;P(c,[[x,lerp(0,vy-150,u)],[x+120*k+4,lerp(0,vy-150,u)],[x+120*k+4,lerp(H,vy+150,u)],[x,lerp(H,vy+150,u)]],lg(c,x,0,x+120*k+4,0,[0,'#e8e6d8'],[1,'#8b8f8a']))}});
const dayStreet=()=>layer('day',c=>{sky(c,[0,'#c9d5cf'],[.4,'#f3dcae'],[.7,'#d9a878'],[1,'#7a5a4c']);const r=rng(14);const cs=['#c8694f','#d9a441','#5f8f8a','#c2b59a','#7f9f6a'];for(let i=0;i<5;i++){const x=i*230-40;P(c,[[x,420+r()*160],[x+220,420+r()*160],[x+220,1400],[x,1400]],cs[i]);P(c,[[x-6,840],[x+230,840],[x+244,930],[x-20,930]],mix(cs[(i+2)%5],'#ffffff',.25));P(c,[[x+30,950],[x+190,950],[x+190,1380],[x+30,1380]],'#4a3a38');for(let k=0;k<9;k++){c.fillStyle=cs[k%5];c.fillRect(x+40+(k%3)*50,980+(k/3|0)*110,36,70)}}
  for(let i=0;i<40;i++){c.fillStyle=mix('#3f6b45','#8fb060',r());c.beginPath();c.ellipse(r()*W,180+r()*260,80,40,0,0,TAU);c.fill()}P(c,[[0,1390],[W,1390],[W,H],[0,H]],'#a98668')});
const busstop=()=>layer('bus',c=>{sky(c,[0,'#2a3d55'],[.45,'#5a7389'],[.62,'#7f97a4'],[1,'#1c2835']);palm(c,120,1130,760,60,'#2a464e',2);palm(c,1000,1130,820,-90,'#2a464e',7);for(let i=0;i<18;i++){const r=rng(i+40);c.fillStyle=mix('#1f3a3c','#456a66',r());c.beginPath();c.ellipse(i*66,1080-r()*70,90,80,0,0,TAU);c.fill()}
  P(c,[[610,700],[1080,650],[1080,700],[610,748]],'#7a4a3e');P(c,[[640,748],[666,746],[666,1180],[640,1180]],'#9b968a');P(c,[[666,746],[1080,704],[1080,1180],[666,1180]],'#4a5a64');P(c,[[690,1010],[1080,1010],[1080,1050],[690,1050]],'#6b5040');
  P(c,[[0,1130],[W,1130],[W,H],[0,H]],lg(c,0,1130,0,H,[0,'#57666e'],[1,'#17212c']));const r=rng(3);c.filter='blur(9px)';for(let i=0;i<34;i++){const y=1160+r()*740,k=(y-1130)/800;c.fillStyle=rgba('#b6cbd6',.25);c.beginPath();c.ellipse(r()*W,y,50+k*130,5+k*14,0,0,TAU);c.fill()}c.filter='none'});
const underside=(m,t,x,y,s,col)=>{actor(m,t,c=>canopyIn(c,x,y,s,col),{tex:.45})};
// ================= SCENES =================
const F=(t,a,b)=>cl((t-a)/(b-a));
const SC=[
// 1 hook — two under one umbrella; the world leans in to whisper
[()=>0,(m,t)=>{const p=t/T['03'];hookShot(m,t,'girl',ss(T['02']-.2,T['02']+1.2,t),1.16+.15*p)}],
// 2 adult, rain-lit window
[()=>T['03']-.45,(m,t,u)=>{if(t>=PH('03',1)-.06)ECU(1.5+.03*(t-PH('03',1)),60,-50);m.save();cam(m,1.04+.035*u,560,760);m.drawImage(room(1),0,0);windowL(m,t,60,200,430,900);m.restore();glassRain(m,t);glow(m,240,700,900,'#7fa6c4',.35);
  const lo=ss(2.2,3.6,u);actor(m,t,c=>head(c,ADULT,{yaw:-.5+.22*lo,gx:-.75+.6*lo,gy:.05+.75*lo,sad:.55+.35*lo,press:.25+.5*lo,trem:osc(t,3.1)*.6*ss(1.6,2.4,u),blink:Math.max(blink(t,.6),lo*.32),tilt:-.02+.035*lo,breath:osc(t,.24),well:.35+.5*lo,pitch:lo*.8,hairBlow:wob(t)},620,690+4*wob(t),1.62+.02*u),{rim:['#a9d0ee',16,5,.95,7],shade:c=>lg(c,200,0,1080,0,[0,'rgba(120,165,205,.18)'],[.5,'rgba(20,30,60,.3)'],[1,'rgba(8,10,28,.68)'])});
  vig(m,.75)}],
// 3 monsoon school yard
[()=>T['04']-.4,(m,t,u)=>{m.save();cam(m,1.02+.025*u,540,1000);put(m,school(),0,0,1.05);
  m.drawImage(tree(),20,0);actor(m,t,c=>front(c,BF,820,1330,.74,{bagUp:1}),{shade:c=>lg(c,0,900,0,1400,[0,'rgba(20,40,70,.3)'],[1,'rgba(20,30,50,.45)'])});
  const x=lerp(-60,455,ss(.2,4.6,u)),st=u>4.5;actor(m,t,c=>{umbrella(c,x+58,800,.72,1,.04+.02*osc(t,.9),{shaft:300});walker(c,GF,x,1400,.86,x/170,{hold:1,stand:st})},{rim:['#dbe9f2',-6,5,.7,4]});splashes(m,t,1230,1800,46);m.restore();
  rain(m,t,{n:230,a:1.1});m.drawImage(nearfol(),-40+u*8,60);glow(m,x+60,900,420,'#ff6b4a',.16);vig(m,.6)}],
// 4 "vaa, kayarikko"
[()=>T['06']-.3,(m,t,u)=>{m.save();cam(m,1.08-.02*u,540,760);m.filter='blur(9px)';put(m,school(),40,-120,1.35);m.filter='none';m.restore();rain(m,t,{n:120,a:.7});const call=ss(T['06']+1.1-(T['06']-.3),T['06']+1.9-(T['06']-.3),u);
  underside(m,t,560+6*wob(t),640,1.02);S(m,[[770,330],[792,1500]],'#2b2326',15);
  actor(m,t,c=>{head(c,GIRL,{yaw:.34-.16*call,gx:.5-.3*call,smile:.45+.55*call,open:.1+.42*call*(.7+.3*Math.abs(osc(t,1.7))),brow:.2+.6*call,tilt:.04+.09*call,blink:blink(t,1.4,2.7),breath:osc(t,.4),hairBlow:1+wob(t)*2},500,760-10*call,1.34);hand(c,782,1290,.86,.1,1,GIRL.skin,'#e9e6dd')},{rim:['#ffd9ae',-13,7,.8,7],shade:c=>rg(c,430,700,900,[0,'rgba(255,170,120,.12)'],[1,'rgba(30,20,50,.5)'])});
  glow(m,520,560,700,'#ff7a50',.2);rain(m,t,{n:26,a:1.2,len:2,speed:2300,seed:9});vig(m,.55)}],
// 5 two minutes
[()=>T['07']-.35,(m,t,u)=>{const s=u*150;m.save();cam(m,1.05,540,1000);put(m,road('w',WARM),0,-160,1.12);
  for(let i=0;i<5;i++){const X=((i*420-s*1.0)%2100+2100)%2100-420;m.save();m.globalAlpha=.85;m.translate(X,1330);m.rotate(.012*wob(t,i*.2));m.drawImage(palmS(i%3),-540,-1400);m.restore()}
  P(m,[[0,1330],[W,1330],[W,H],[0,H]],lg(m,0,1330,0,H,[0,'#8f7564'],[.5,'#4d454a'],[1,'#1c1c26']));for(let i=0;i<16;i++){const X=((i*170-s*1.6)%2700+2700)%2700-300;m.fillStyle='rgba(255,226,185,.22)';m.beginPath();m.ellipse(X,1420+(i*83%380),90,10,0,0,TAU);m.fill()}
  const ph=t*.92;soft(m,5,.22,c=>{c.translate(0,2860);c.scale(1,-1);duo(c,t,ph)});
  actor(m,t,c=>duo(c,t,ph),{rim:['#ffe0b0',8,5,.85,4]});m.restore();rain(m,t,{n:150,col:'#ffe9cf',a:.85});splashes(m,t,1440,1860,30);glow(m,640,700,900,'#ffcf90',.28);soft(m,7,1,c=>{for(let i=0;i<4;i++){const X=((i*700-s*3.4)%2800+2800)%2800-700;if(X<1500)banana(c,X,1900,360,'#1a2a26','#33503f',wob(t))}});vig(m,.5)}],
// 6 morning corridor
[()=>T['08']-.35,(m,t,u)=>{const p=u/(T['10']-T['08']);m.save();cam(m,1.02+.16*p,560,860);m.drawImage(corridor(),0,0);const tr=ss(T['09']-T['08']+.1,T['09']-T['08']+1.1,u);
  const G=[[880,1330,1.0,1,'girl'],[1010,1420,1.12,1,'boy'],[760,1090,.52,1,'girl'],[830,1120,.58,1,'boy'],[250,1160,.6,0,'boy'],[150,1260,.8,0,'girl']];
  for(const [x,y,s,fl,k] of G)actor(m,t,c=>walker(c,k=='girl'?GF:BF,x+tr*(fl?-14:10),y+40,s,.0,{stand:1,flip:fl?tr>.35:tr<.35,nod:.12*tr}),{shade:c=>{const g=c.createLinearGradient(0,600,0,1500);g.addColorStop(0,`rgba(14,20,36,${.35+.5*tr})`);g.addColorStop(1,`rgba(10,14,28,${.5+.45*tr})`);return g}});
  const q=ss(0,4.2,u);actor(m,t,c=>{back(c,GF,lerp(500,535,q),lerp(1690,1370,q),lerp(1.45,.86,q),u*.85*(1-.0*tr));},{rim:['#e6f1f5',9,4,.8,4]});m.restore();tint(m,mix('#ffffff','#5d7aa6',tr),.75);glow(m,150,760,700,'#cfe6f2',.35*(1-.5*tr));vig(m,.45+.35*tr,540,1000)}],
// 7 whispers
[()=>T['10']-.3,(m,t,u)=>{sky(m,[0,'#24344a'],[.5,'#5a7286'],[1,'#101827']);glow(m,540,760,800,'#a9c6d8',.5);const r=rng(3);
  for(let i=0;i<9;i++){const pr=cl(u*.9-i*.12);if(pr>0)scrawl(m,150+(i*317%800),220+(i*211%560)+osc(t,.3,i*.2)*10,.8+r()*.8,i+5,`rgba(10,14,28,${.55*pr})`,pr,8)}
  const l=5*osc(t,2.1)*ss(.2,.8,u);const D='#0b111e';actor(m,t,c=>{sil(c,860,930,.86,'#1a2536',{flip:1,eye:.7});sil(c,540,900+l*.6,.9,'#141e2e',{eye:.8,girl:1})},{});
  actor(m,t,c=>{sil(c,230+10*ss(0,2,u),1180+l,1.45,D,{girl:1,hand:1,eye:.95});sil(c,870-10*ss(0,2,u),1230-l,1.5,D,{flip:1,eye:.95})},{rim:['#9cc0d8',7,6,.8,4]});vig(m,.7)}],
// 8 the girl's smile goes
[()=>T['11']-.35,(m,t,u)=>{if(t>=PH('11',1)-.08&&t<PH('11',2)-.05)ECU(1.55+.05*(t-PH('11',1)),30);const k=ss(.6,3.0,u),dn=ss(2.7,3.7,u);m.save();cam(m,1.02+.02*u,540,720);m.filter='blur(12px)';put(m,corridor(),-60,40,1.3);m.filter='none';m.restore();tint(m,'#3f5a80',.55+.4*k);
  for(let i=0;i<13;i++){const a=i/13*TAU+t*.05,R=lerp(900,470,ss(.3+i*.12,2.8+i*.1,u));scrawl(m,540+Math.cos(a)*R*.86,760+Math.sin(a)*R*1.15,1.15,i+20,`rgba(6,8,18,${.8*k})`,1,10)}
  const side=u<1.9?ss(.5,.8,u)-2*ss(1.1,1.5,u)*1:-1*(1-ss(1.9,2.4,u));
  actor(m,t,c=>head(c,GIRL,{yaw:side*.2,gx:side*.85*(1-dn),gy:dn*.95,smile:.4*(1-ss(.2,1.2,u))-.25*k,sad:.95*k,press:.55*k,blink:Math.max(blink(t,.9,2.3),dn*.42),trem:k*osc(t,3.7)*.7,well:k*.85,tilt:.09*dn,pitch:2.0*dn,blush:k,breath:osc(t,.55)},540,720+36*dn,1.5),{rim:['#a8c8e2',14,6,.75,7],shade:c=>lg(c,0,300,0,1500,[0,`rgba(16,26,56,${.12+.25*k})`],[1,`rgba(8,10,26,${.45+.3*k})`])});vig(m,.55+.3*k)}],
// 9 folding the umbrella
[()=>T['12']-.4,(m,t,u)=>{m.save();cam(m,1.03+.02*u,540,900);m.drawImage(room(1),0,0);windowL(m,t,640,180,360,640);m.restore();glow(m,820,520,760,'#83a9c4',.4);const f=1-ss(.7,1.9,u);
  m.save();m.filter='blur(20px)';m.fillStyle='rgba(0,0,0,.5)';m.beginPath();m.ellipse(540,1660,300*f+90,40,0,0,TAU);m.fill();m.restore();
  actor(m,t,c=>{const s=1.38;umbrella(c,540,430+90*(1-f),s,f,-.03+.04*(1-f),{shaft:470});hand(c,548,1130-(1-f)*70,1.0,-1.25,.95,GIRL.skin,'#e9e6dd',0);hand(c,536,lerp(860,1035,1-f)+20,1.0,1.2,.95,GIRL.skin,'#dcd8cd',1)},{rim:['#b4d4ea',-10,6,.8,5],shade:c=>lg(c,0,300,0,1600,[0,'rgba(10,20,50,.12)'],[1,'rgba(8,8,24,.6)'])});
  const r=rng(8);for(let i=0;i<26;i++){const q=cl(u-1.2-r()*.4);if(q>0&&q<1){m.fillStyle=`rgba(210,230,245,${1-q})`;m.beginPath();m.arc(540+(r()-.5)*(200+q*600),900+q*q*800+(r()-.5)*200,3+r()*4,0,TAU);m.fill()}}vig(m,.7)}],
// 10 folding herself — the room closes in
[()=>T['13']-.4,(m,t,u)=>{const k=ss(.6,4.3,u);m.fillStyle='#070910';m.fillRect(0,0,W,H);const w=lerp(1180,500,k),h=lerp(1980,900,k),cx=540,cy=lerp(960,900,k);
  m.save();m.translate(cx,cy);m.save();m.scale(w/W,h/H);m.drawImage(room(1),-540,-960);m.restore();
  P(m,[[-w/2,-h/2],[-w/2-90,-h/2-140],[w/2+90,-h/2-140],[w/2,-h/2]],'#0c101a');P(m,[[-w/2,-h/2],[-w/2-400,-h/2-300],[-w/2-400,h/2+300],[-w/2,h/2]],'#0d1420');P(m,[[w/2,-h/2],[w/2+400,-h/2-300],[w/2+400,h/2+300],[w/2,h/2]],'#0a0f19');P(m,[[-w/2,h/2],[-w/2-400,h/2+400],[w/2+400,h/2+400],[w/2,h/2]],'#160d12');
  m.strokeStyle='rgba(130,165,195,.3)';m.lineWidth=3;m.strokeRect(-w/2,-h/2,w,h);m.restore();
  const fy=cy+h*.46;glow(m,cx-60,fy-330,480,'#7da5c4',.42);actor(m,t,c=>seated(c,cx,fy,lerp(1.42,1.18,k),k,t),{rim:['#a9cce6',10,7,.9,5],shade:c=>lg(c,0,fy-500,0,fy,[0,'rgba(12,20,50,.12)'],[1,'rgba(6,8,22,.55)'])});vig(m,.7)}],
// 11 laughter swallowed
[()=>T['14']-.4,(m,t,u)=>{const k=ss(.75,1.5,u);m.save();m.filter='blur(10px)';put(m,dayStreet(),0,-60,1.15);m.filter='none';m.restore();tint(m,mix('#ffe8c8','#5a6f94',k),.85);
  actor(m,t,c=>{head(c,ADULT,{yaw:.12-.2*k,smile:1-.85*k,open:(.75+.2*osc(t,2.6))*(1-ss(.8,1.35,u)),brow:.5*(1-k),sad:.75*k,gx:-.75*k,gy:.2*k,tilt:-.07+.07*k+.02*osc(t,2.6)*(1-k),blink:u<.7?.35:blink(t,.2,2.1),breath:osc(t,1.3)*(1-k)},540,700,1.46);
    const hy=lerp(2100,905,ss(.55,1.3,u));hand(c,585,hy+20,1.16,-.62,.18,ADULT.skin,ADULT.cloth)},{rim:[k>.5?'#a8c4de':'#ffe1ad',14,7,.85,7],shade:c=>rg(c,420,600,1100,[0,`rgba(20,30,70,${.18*k})`],[1,`rgba(14,14,40,${.3+.4*k})`])});vig(m,.4+.4*k)}],
// 12 the red one
[()=>T['15']-.3,(m,t,u)=>{const cols=['#c98a2b','#2f8f83','#c22a2c','#7b4a9c','#d06a3a','#3f76b5'],k=ss(.2,2.5,u);m.save();cam(m,1.03+.03*u,540,820);m.fillStyle=lg(m,0,0,W,0,[0,'#4a2c22'],[.5,'#2a1a1a'],[1,'#3a231e']);m.fillRect(0,0,W,H);S(m,[[0,330],[W,330]],'#9a8a78',16);
  actor(m,t,c=>{cols.forEach((col,i)=>{const drain=ss(.15+Math.abs(i-2)*-.25+.9,.9+Math.abs(i-2)*-.25+.9,u),g='#5b6068',cc=i==2?mix(col,'#4a3236',ss(1.7,2.6,u)):mix(col,g,ss(.1+i*.22,.8+i*.22,u)),sw=osc(t,.35,i*.17)*6+(i==2?-46*ss(1.3,2.0,u):0),x=100+i*176+sw*(i==2?1:.6);S(c,[[x,330],[x,300,x+20,296]],'#a9a196',7);S(c,[[x-66,412],[x,356],[x+66,412]],'#6b4a35',12);
     P(c,[[x-74,400],[x-88,800,x-92-sw,1100,x-88-sw,1390],[x-40-sw,1412,x+40-sw,1376,x+88-sw,1396],[x+92-sw,1100,x+86,800,x+74,400],[x+30,384,x-30,384,x-74,400]],lg(c,x-90,0,x+90,0,[0,mix(cc,'#ffffff',.22)],[.45,cc],[1,mix(cc,'#0a0610',.5)]));
     for(let q=0;q<4;q++)S(c,[[x-50+q*34,430],[x-60+q*38,900,x-56+q*36-sw,1380]],rgba('#0a0610',.2),8);S(c,[[x-88-sw,1360],[x,1386,x+88-sw,1364]],mix(cc,'#ffd98a',.5),10)})
     },{shade:c=>lg(c,0,300,0,1500,[0,'rgba(10,8,20,.1)'],[1,'rgba(8,6,18,.55)'])});
  const rx=lerp(1200,560,ss(.3,1.05,u))+lerp(0,760,ss(2.0,2.8,u));actor(m,t,c=>hand(c,rx,900+osc(t,2.5)*3*k,1.25,-1.15,.3*ss(.9,1.3,u)*(1-ss(1.7,2,u)),ADULT.skin,ADULT.cloth),{rim:['#d8e2ea',-8,-6,.7,5]});m.restore();tint(m,mix('#ffffff','#7c8cab',k),.8);vig(m,.65)}],
// 13 the deleted photograph
[()=>T['16']-.35,(m,t,u)=>{m.fillStyle=lg(m,0,0,W,H,[0,'#18233a'],[1,'#0a0e1b']);m.fillRect(0,0,W,H);m.save();cam(m,1+.02*u,540,800);const del=ss(2.5,3.7,u),px=270,py=300,pw=540,ph=1010;glow(m,540,800,900,'#6f93c0',.35*(1-del*.5));
  actor(m,t,c=>{hand(c,470,1390,1.75,.1,.45,ADULT.skin,ADULT.cloth)},{});
  m.fillStyle='#0b0c12';m.beginPath();m.roundRect(px-24,py-34,pw+48,ph+68,62);m.fill();m.strokeStyle='#52607a';m.lineWidth=4;m.stroke();m.save();m.beginPath();m.roundRect(px,py,pw,ph,38);m.clip();m.fillStyle='#11141d';m.fillRect(px,py,pw,ph);
  m.save();m.globalAlpha=1-del;const sc=1-.35*del;m.translate(540,720+del*260);m.scale(sc,sc);m.translate(-540,-720);m.drawImage(photo(),px,py+60,pw,760);m.restore();
  if(del>0&&del<1){const r=rng(5);for(let i=0;i<60;i++){m.fillStyle=rgba(['#c22a2c','#e0b48c','#51687e'][i%3],1-del);const a=r()*TAU,d=del*r()*330;m.fillRect(540+Math.cos(a)*d*.9,800+Math.sin(a)*d+del*150,7,7)}}
  const pr=ss(2.1,2.4,u)*(1-ss(2.6,2.9,u));m.fillStyle='#1c212e';m.fillRect(px,py+850,pw,170);m.save();m.translate(540,py+920);m.scale(1-.14*pr,1-.14*pr);m.strokeStyle=mix('#d6dde8','#ff6f61',pr);m.lineWidth=7;m.strokeRect(-26,-24,52,62);S(m,[[-38,-26],[38,-26]],m.strokeStyle,7);S(m,[[-12,-38],[12,-38]],m.strokeStyle,7);for(const q of [-11,0,11])S(m,[[q,-8],[q,24]],m.strokeStyle,4);m.restore();
  P(m,[[px,py],[px+260,py],[px+40,py+ph],[px,py+ph]],'rgba(255,255,255,.035)');m.restore();
  const hes=ss(.6,1.5,u),a=ss(1.95,2.3,u),b=ss(2.6,3.1,u),tx=lerp(860,655,hes)-60*a+130*b,ty=lerp(1540,1390,hes)-60*a+110*b+(1-a)*osc(t,2.2)*5;
  actor(m,t,c=>{S(c,[[tx+230,ty+420],[tx+120,ty+130],[tx,ty]],mix(ADULT.skin,'#3a1812',.4),84);S(c,[[tx+230,ty+420],[tx+120,ty+130],[tx,ty]],ADULT.skin,74);c.fillStyle='rgba(244,200,172,.85)';c.beginPath();c.ellipse(tx-10,ty-10,21,27,-.5,0,TAU);c.fill();P(c,[[tx+110,ty+330],[tx+90,ty+620],[tx+500,ty+620],[tx+360,ty+300]],ADULT.cloth)},{rim:['#9fc0ea',10,10,.8,6]});m.restore();vig(m,.6)}],
// 14 mirror
[()=>T['17']-.4,(m,t,u)=>{const L=T['19']-T['17'],n=ss(T['18']-T['17']-.6,T['18']-T['17']+1.2,u);m.save();cam(m,1.0+.015*u+.3*ss(PH('17',1)-.2,T['18']+.9,t),560,740);m.drawImage(room(1),0,0);glow(m,100,500,700,'#7fa6c4',.35);
  m.save();m.beginPath();m.ellipse(560,760,372,540,0,0,TAU);m.clip();m.fillStyle=lg(m,200,200,900,1300,[0,'#4d6880'],[1,'#172232']);m.fillRect(150,180,830,1180);
  const gl=n*(.5+.5*Math.abs(osc(t,2.7)));actor(m,t,c=>head(c,ADULT,{yaw:.12,sad:.55+.4*n,gx:-.15,gy:.1,press:.4,well:.4+.4*n,trem:n*osc(t,3.3)*.5,blink:blink(t,.4,3.1),breath:osc(t,.3)},560,700,1.18),{alpha:1-.25*n,blur:n*3,shade:c=>lg(c,300,0,850,0,[0,'rgba(110,150,190,.2)'],[1,`rgba(6,8,24,${.45+.3*n})`])});
  for(let i=0;i<15;i++){const q=cl(n*1.7-i*.07);if(q>0)scrawl(m,430+(i*137%290),470+(i*89%470)+osc(t,1.1,i*.3)*4,1.25,i+60,`rgba(5,6,14,${.9*q})`,q,11)}
  P(m,[[230,300],[420,240],[330,1250],[170,1000]],'rgba(220,238,250,.06)');m.restore();
  m.strokeStyle='#2c1a14';m.lineWidth=52;m.beginPath();m.ellipse(560,760,394,562,0,0,TAU);m.stroke();m.strokeStyle='#8a5a36';m.lineWidth=22;m.beginPath();m.ellipse(560,760,402,570,0,0,TAU);m.stroke();m.strokeStyle='rgba(240,196,140,.5)';m.lineWidth=5;m.beginPath();m.ellipse(556,754,408,576,0,2.4,4.6);m.stroke();m.restore();
  actor(m,t,c=>{c.save();c.translate(-40+6*wob(t),0);P(c,[[-60,1980],[-70,1560,10,1430,130,1390],[120,1300],[40,1230,20,1060,70,960],[130,850,330,860,372,980],[404,1090,380,1230,300,1310],[300,1390],[420,1430,500,1540,500,1980]],'#141a28');for(let i=0;i<9;i++){c.fillStyle=i%2?'#0f0c14':'#1a151f';c.beginPath();c.ellipse(215+osc(i*.1,1)*6,1240+i*52,40-i,34,(i%2?-.4:.4),0,TAU);c.fill()}c.restore()},{rim:['#8fb4d2',-12,6,.75,7],blur:2.5});vig(m,.65,540,900)}],
// 15 years later — daylight street, she sees her
[()=>T['19']-.5,(m,t,u)=>{const tu=ss(2.0,3.0,u);m.save();cam(m,1.03+.03*u,650,800);put(m,dayStreet(),-10*u,0,1.12);const X=t*70;soft(m,4,.55,c=>{for(let i=0;i<4;i++){walker(c,{...AF,top:['#a5705a','#6f8f86','#c9a35a','#7a6f95'][i],kind:i%2?'boy':'adult',h:i%2?800:760},((i*410+X*(i%2?1:-1))%1500+1500)%1500-200,1470,.78,t*.8+i*.3,{flip:!(i%2)});}});
  friendMini(m,t,700,1560,1.02+.05*u,tu);m.restore();tint(m,'#ffeccb',.7);
  actor(m,t,c=>{c.save();c.translate(-120-20*u,60);P(c,[[-60,1960],[-60,1420,60,1330,170,1290],[160,1190],[70,1120,50,900,110,800],[180,690,400,700,448,830],[480,950,450,1110,356,1190],[356,1290],[470,1330,570,1430,580,1960]],'#26303e');for(let i=0;i<12;i++){c.fillStyle=i%2?'#17121b':'#221a24';c.beginPath();c.ellipse(262+osc(i*.1,1)*6,1130+i*56,44-i,36,(i%2?-.4:.4),0,TAU);c.fill()}c.restore()},{blur:4,rim:['#ffe2ae',-12,6,.9,8]});glow(m,820,300,800,'#fff0c4',.35);vig(m,.4)}],
// 16 friend, warm, asking
[()=>T['20']-.3,(m,t,u)=>{if(t>=T['21']-.12)ECU(1.28+.03*(t-T['21']),10,30);m.save();cam(m,1.05+.012*u,540,760);m.filter='blur(11px)';put(m,dayStreet(),-60,-40,1.3);m.filter='none';m.restore();tint(m,'#ffeccb',.7);const sp=talk(t,'21'),lead=ss(T['20']+1.0-(T['20']-.3),T['20']+2-(T['20']-.3),u);
  actor(m,t,c=>head(c,FRIEND,{yaw:-.22+.05*wob(t),gx:-.2,smile:.55+.4*(1-sp)*(.4+.6*(1-lead*.3)),open:sp*.62,brow:.35+.35*lead,tilt:.05+.05*lead+.01*wob(t,2),blink:blink(t,2.1,2.9),breath:osc(t,.3)},560,720,1.5),{rim:['#fff0c2',-14,7,.95,8],shade:c=>rg(c,680,560,1100,[0,'rgba(255,214,150,.12)'],[1,'rgba(70,30,30,.4)'])});glow(m,900,250,800,'#fff0c4',.4);vig(m,.35)}],
// 17 the silence
[()=>T['21']+2.15,(m,t,u)=>{if(t>=T['22']-.25)ECU(1.62+.035*(t-T['22']),50);const k=ss(.5,2.2,u),k2=ss(2.2,5.2,u);m.save();cam(m,1.02+.02*u,540,700);m.filter='blur(12px)';put(m,dayStreet(),70,-20,1.3);m.filter='none';m.restore();tint(m,mix('#ffeccb','#34476e',.35+.65*k),.75+.2*k);
  actor(m,t,c=>head(c,ADULT,{yaw:.14-.1*k2,gx:.2*(1-k),gy:.05+.4*k2,sad:.35+.65*k,smile:.28*(1-k),press:.3+.4*k,trem:osc(t,4.1)*.9*ss(1.2,2.4,u),well:.25+.75*k,tear:ss(T['22']-.05,E['22']+.5,t),blink:Math.max(u>.8&&u<1.05?1:0,u>2.5&&u<2.8?1:0,k2*.22),breath:osc(t,.5)*(.5+k),blush:k*.5},540,700,1.56+.05*ss(0,6,u)),{rim:[mix('#ffe7b8','#a9c8e6',k),14,6,.85,7],shade:c=>rg(c,430,640,1100,[0,`rgba(20,34,74,${.2*k})`],[1,`rgba(10,12,34,${.35+.35*k})`])});vig(m,.4+.4*k)}],
// 18 one word
[()=>T['23']-.7,(m,t,u)=>{m.fillStyle='#05070d';m.fillRect(0,0,W,H);glow(m,540,900,800,'#3a5674',.55);const f=.95,y=lerp(120,980,Math.pow(cl(u/f),2));if(u<f){P(m,[[540,y-46],[562,y-6,566,y+20,540,y+24],[514,y+20,518,y-6,540,y-46]],'#0a0d18');m.strokeStyle='rgba(170,205,232,.8)';m.lineWidth=2.5;m.stroke();m.fillStyle='rgba(230,242,250,.9)';m.beginPath();m.ellipse(531,y+6,4,8,.2,0,TAU);m.fill()}
  else{const v=u-f;for(let i=0;i<9;i++){const q=v-i*.16;if(q>0){m.strokeStyle=`rgba(150,190,222,${cl(.75-q*.32)})`;m.lineWidth=lerp(7,1.5,cl(q/2));m.beginPath();m.ellipse(540,1000,q*330,q*96,0,0,TAU);m.stroke()}}
   m.save();m.filter='blur(6px)';m.fillStyle='rgba(1,2,6,.9)';const r=rng(3);for(let i=0;i<16;i++){const a=i/16*TAU,R=v*(150+r()*110);m.beginPath();m.ellipse(540+Math.cos(a)*R*.7,1000+Math.sin(a)*R*.22,R*.42,R*.14,0,0,TAU);m.fill()}m.restore()}vig(m,.6)}],
// 19 fifteen years: the umbrella on its nail
[()=>T['24']-.5,(m,t,u)=>{const L=T['25']-T['24']-.1,p=ss(.1,L,u),yr=p*15,ph=yr%1,day=Math.sin(ph*Math.PI);m.save();cam(m,1.0+.1*p,540,800);m.drawImage(room(0),0,0);tint(m,'#141d33',.75-.6*day);
  m.save();m.globalCompositeOperation='screen';m.filter='blur(14px)';const sx=lerp(-500,900,ph);m.fillStyle=`rgba(255,214,150,${.5*day})`;for(let i=0;i<3;i++)P(m,[[sx+i*150,260],[sx+i*150+110,260],[sx+i*150+330,1300],[sx+i*150+200,1300]],m.fillStyle);m.restore();
  m.fillStyle='#17120f';m.beginPath();m.arc(540,372,13,0,TAU);m.fill();m.save();m.globalAlpha=.4;m.filter='blur(12px)';umbrella(m,540+lerp(60,-60,ph),1040,1.5,0,Math.PI,{col:'#05060a',shaft:395});m.restore();
  actor(m,t,c=>umbrella(c,540,1030,1.5,0,Math.PI+.015*osc(t,.6),{col:mix('#c22a2c','#5d4448',p*.8),shaft:395}),{rim:['#ffdfae',8,4,.7*day,4]});
  // cobweb + dust
  m.save();m.globalAlpha=p;m.strokeStyle='rgba(220,226,232,.5)';m.lineWidth=2;for(let i=0;i<7;i++){const a=.15+i*.23;S(m,[[556,420],[556+Math.cos(a)*300,420+Math.sin(a)*250]],'rgba(220,226,232,.4)',1.8)}for(let k=1;k<7;k++){m.beginPath();for(let i=0;i<7;i++){const a=.15+i*.23,R=k*44*p;m[i?'lineTo':'moveTo'](556+Math.cos(a)*R,420+Math.sin(a)*R*.84)}m.stroke()}m.restore();
  const r=rng(2);for(let i=0;i<70;i++){m.fillStyle=`rgba(255,236,205,${.35*day*r()+.05})`;m.beginPath();m.arc((r()*W+t*12)%W,(r()*1500+t*20*r())%1500,1.5+r()*3,0,TAU);m.fill()}
  for(let i=0;i<15;i++){const a=cl(yr-i);S(m,[[285+i*36,1250],[285+i*36,1250-46*a]],'rgba(232,222,205,.75)',5)}
  m.restore();vig(m,.65)}],
// 20 today, rain, a child waiting
[()=>T['25']-.45,(m,t,u)=>{const z=ss(1.6,4.8,u);m.save();cam(m,1.02+.32*z,430,1000);m.drawImage(busstop(),0,0);actor(m,t,c=>front(c,GF,430,1380,.86,{hug:1,sad:.85,gy:.5,blink:blink(t,.3,2.6),well:.4,press:.4}),{rim:['#c6dff0',-6,4,.8,4],shade:c=>lg(c,0,850,0,1400,[0,'rgba(20,40,80,.2)'],[1,'rgba(14,20,44,.5)'])});splashes(m,t,1200,1850,60);m.restore();rain(m,t,{n:260,a:1.15});m.save();m.filter='blur(5px)';m.drawImage(nearfol(),20-u*10,80);m.restore();vig(m,.65,480,1000)}],
// 21 the umbrella opens; colour comes back
[()=>T['27']-.4,(m,t,u)=>{const o=u<.75?0:cl(1+Math.exp(-(u-.75)*7)*-Math.cos((u-.75)*15)),w=ss(.7,1.5,u);m.save();cam(m,1.03+.03*u,540,800);m.drawImage(busstop(),0,0);m.save();m.globalAlpha=w;put(m,road('w',WARM),0,0,1.05);m.restore();m.restore();rain(m,t,{n:200});
  if(w>0)glow(m,540,700,1000,'#ff6a45',.4*w);actor(m,t,c=>{head(c,ADULT,{gy:-.9+.5*w,sad:.35*(1-w),smile:.3*w,open:.1*w,brow:.55,blink:u>.72&&u<.9?1:0,pitch:-1.4},540,1010,1.0)},{rim:[mix('#b8d4ea','#ffd3a0',w),12,7,.85,6]});
  actor(m,t,c=>umbrella(c,688,lerp(560,330,ss(.4,.9,u)),1.62,cl(o,0,1.12),lerp(-.2,-.08,ss(.3,.95,u)),{shaft:660}),{rim:['#ffd9b0',-10,-6,.8,5]});{const a=lerp(-.2,-.08,ss(.3,.95,u)),y=lerp(560,330,ss(.4,.9,u));actor(m,t,c=>hand(c,688-Math.sin(a)*1010+4,y+Math.cos(a)*1010+20,.95,a*.5,1,ADULT.skin,ADULT.cloth),{rim:[mix('#b8d4ea','#ffd3a0',w),12,7,.85,6]})}
  const r=rng(8);for(let i=0;i<60;i++){const q=cl((u-.78)*1.3);if(q>0&&q<1){const a=r()*TAU,d=q*(300+r()*700);m.fillStyle=`rgba(255,240,226,${1-q})`;m.beginPath();m.arc(660+Math.cos(a)*d,520+Math.sin(a)*d*.7+q*q*260,3+r()*5,0,TAU);m.fill()}}vig(m,.5)}],
// 22 "vaa… kayarikko" — echo of shot 4
[()=>T['28']-.35,(m,t,u)=>{m.save();cam(m,1.07-.012*u,540,760);m.filter='blur(9px)';put(m,road('w',WARM),30,-40,1.3);m.filter='none';m.restore();rain(m,t,{n:110,a:.7,col:'#ffe9cf'});underside(m,t,560+5*wob(t),620,1.05);const k=ss(.3,1.3,u),sp=talk(t,'28');
  actor(m,t,c=>{head(c,ADULT,{yaw:-.3+.1*k,gx:-.3,gy:.5-.1*k,smile:.35+.5*k,open:sp*.4,brow:.25+.2*k,sad:.18,tilt:-.03-.06*k,well:.45,blink:blink(t,.9,2.6),breath:osc(t,.35),hairBlow:wob(t)},520,730,1.42);S(c,[[800,300],[824,1460]],'#2b2326',15);hand(c,822,1330,.95,.08,1,ADULT.skin,ADULT.cloth)},{rim:['#ffdcae',-13,7,.85,7],shade:c=>rg(c,420,680,950,[0,'rgba(255,170,120,.12)'],[1,'rgba(40,18,40,.45)'])});glow(m,520,520,760,'#ff8a5c',.22);vig(m,.5)}],
// 23 let them call me anything
[()=>T['29']-.4,(m,t,u)=>{const s=u*120;m.save();cam(m,1.05+.02*u,500,1000);put(m,road('w',WARM),0,-160,1.12);
  soft(m,4+8*ss(.8,3.4,u),.75,c=>{for(let i=0;i<4;i++){const q=1-ss(.8+i*.3,2.6+i*.3,u);if(q<=0)continue;c.save();c.globalAlpha=q;sil(c,130+i*280,1010+(1-q)*60,.5,'#1c2436',{flip:i>1,girl:i%2,eye:.6*q});scrawl(c,150+i*270,760+(1-q)*160,.8,i+80,'#141a2a',1,9);c.restore()}});
  P(m,[[0,1360],[W,1360],[W,H],[0,H]],lg(m,0,1360,0,H,[0,'#a78670'],[.5,'#5a4d50'],[1,'#1f1d28']));for(let i=0;i<16;i++){const X=((i*170-s*1.6)%2700+2700)%2700-300;m.fillStyle='rgba(255,226,185,.25)';m.beginPath();m.ellipse(X,1450+(i*83%360),90,10,0,0,TAU);m.fill()}
  const ph=t*.85,D=c=>{umbrella(c,570,470,1.04,1,.05+.02*osc(t,.85),{shaft:410});walker(c,GF,650,1480,.86,ph*1.12+.2,{smile:1});walker(c,AF,470,1480,1,ph,{hold:1,nod:.06,smile:1})};soft(m,5,.2,c=>{c.translate(0,2980);c.scale(1,-1);D(c)});actor(m,t,D,{rim:['#ffe2b2',8,5,.9,4]});m.restore();rain(m,t,{n:130,col:'#ffe9cf',a:.8});glow(m,640,640,900,'#ffcf90',.35);vig(m,.45)}],
// 24 her name is hers
[()=>T['30']-.4,(m,t,u)=>{ECU(1+.26*ss(PH('30',1)-.9,E['30'],t),20*ss(PH('30',1)-.9,E['30'],t));const k=ss(.8,2.2,u);m.save();cam(m,1.04+.02*u,540,740);m.filter='blur(9px)';put(m,road('w',WARM),-20,-40,1.3);m.filter='none';m.restore();rain(m,t,{n:90,a:.6,col:'#ffe9cf'});underside(m,t,560,600,1.08);S(m,[[830,300],[850,1500]],'#2b2326',15);
  actor(m,t,c=>head(c,ADULT,{yaw:-.28*(1-k),gx:-.5*(1-k),gy:.25*(1-k),smile:.18+.4*ss(1.6,3.2,u),brow:.12,tilt:.03*(1-k),well:.35,press:.15,blink:u>.75&&u<1?1:blink(t,2.0,3.9),breath:osc(t,.28),lipc:mix(ADULT.lip,'#b23a38',.55)},540,710,1.52),{rim:['#ffdcae',-13,7,.9,7],shade:c=>rg(c,440,640,1000,[0,'rgba(255,180,130,.12)'],[1,'rgba(40,18,40,.4)'])});glow(m,520,500,800,'#ff8a5c',.24);vig(m,.5)}],
// 25 match the first frame → loop
[()=>E['30']+.35,(m,t,u)=>{hookShot(m,t,'both',0,lerp(1.3,1.16,ss(0,2.6,u)),1-ss(1.3,2.5,u))}],
];
// ---- composite helpers
const SF=cv();function soft(m,b,a,fn){clr(SF);SF.save();SF.setTransform(m.getTransform());fn(SF);SF.restore();m.save();m.setTransform(1,0,0,1,0,0);m.globalAlpha*=a;m.filter=`blur(${b}px)`;m.drawImage(SF.canvas,0,0);m.restore()}

function talk(t,id){const w=TL.find(x=>x.id==id).words;for(const [a,b] of w)if(t>=a-.04&&t<=b+.02)return .35+.65*Math.abs(Math.sin((t-a)*13));return 0}
function duo(c,t,ph){umbrella(c,560,600,.95,1,.03+.02*osc(t,.92),{shaft:330});walker(c,BF,726,1430,.98,ph+.2,{});walker(c,GF,448,1430,.98,ph,{hold:1,smile:1})}
function hookShot(m,t,who,dark,z,warm=0){m.save();cam(m,z,540,1000);m.drawImage(road('c',COLD),0,0);if(warm>0){m.save();m.globalAlpha=warm;m.drawImage(road('w',WARM),0,0);m.restore()}
  const ph=t*.8,dr=c=>{if(who=='girl'){back(c,GF,470,1470,1.06,ph);back(c,BF,632,1474,1.04,ph+.45)}else{back(c,AF,455,1490,1.0,ph);back(c,GF,640,1474,1.02,ph+.45)}umbrella(c,548,who=='girl'?690:560,1.22,1,.012*osc(t,.8),{shaft:who=='girl'?330:440})};
  soft(m,7,.25,c=>{c.translate(0,2950);c.scale(1,-1);dr(c)});
  glow(m,548,900,560,'#ff5a3c',.34);actor(m,t,dr,{rim:[mix('#dfeaf2','#ffe0b4',warm),0,9,.75,5]});splashes(m,t,1200,1860,46);m.restore();rain(m,t,{n:240,a:1.15,col:mix('#bcd3e6','#ffe6cc',warm)});
  if(dark>0){const D='#060a14';actor(m,t,c=>{sil(c,lerp(-380,150,dark),1390,1.45,D,{girl:1,eye:.9*dark});sil(c,lerp(1460,930,dark),1430,1.5,D,{flip:1,eye:.9*dark});},{rim:['#86aecb',8,-5,.75,5]});tint(m,'#0a1226',.35*dark,'source-over')}vig(m,.62)}
function glassRain(m,t){const r=rng(17);m.save();for(let i=0;i<16;i++){const x=r()*W,v=.05+r()*.1,y=((r()*2200+t*v*900)%2200)-150,w=4+r()*5;m.fillStyle='rgba(205,226,242,.13)';m.fillRect(x-w*.3,y-160,w*.6,160);m.fillStyle='rgba(225,240,250,.4)';m.beginPath();m.ellipse(x,y,w,w*1.5,0,0,TAU);m.fill()}m.restore()}
function photo(){return layer('photo',c=>{c.drawImage(road('w',WARM),-40,-100);canopyIn(c,560,560,1.0);S(c,[[800,300],[820,1500]],'#2b2326',14);head(c,ADULT,{smile:.95,open:.5,brow:.5,tilt:.08,lipc:'#b5302f'},540,700,1.4)},{raw:1,h:1520})}
function seated(c,x,y,s,k,t){c.save();c.translate(x,y);c.scale(s,s);const f=1-k*.1,b=osc(t,.3)*4*(1-k*.5);c.scale(1,f+.02);const cl0=ADULT.cloth,cd=mix(cl0,'#0b0d18',.4),pn='#cfc8b8';
  P(c,[[-120,0],[-150,-150,-120,-300+b,-66,-344+b],[40,-360+b],[110,-280,90,-100,96,0]],lg(c,-140,0,110,0,[0,mix(cl0,'#ffffff',.14)],[1,cd]));
  S(c,[[-10,-46],[118,-250+k*10],[150,-22]],mix(pn,'#101424',.35),74);S(c,[[-40,-40],[86,-262+k*10],[124,-18]],pn,72);P(c,[[88,-10],[96,-44,150,-40,196,-14],[196,4],[88,4]],ADULT.skin);
  // bowed head
  c.save();c.translate(4+k*42,-392+k*54+b);c.rotate(.28+k*.5);c.fillStyle=ADULT.skin;c.beginPath();c.ellipse(26,8,60,76,-.1,0,TAU);c.fill();P(c,[[84,-6],[104,16,84,30],[70,50]],ADULT.skin);P(c,[[70,-62],[20,-120,-86,-104,-84,0],[-80,72,-30,90,-14,66],[0,20,10,-30,70,-62]],ADULT.hair);S(c,[[44,4],[56,10,68,5]],'#1a0b0b',5);S(c,[[38,-18],[52,-28,70,-20]],'#1a0b0b',5);S(c,[[60,46],[70,46,78,42]],'#5b2422',4);c.restore();
  for(let i=0;i<9;i++){c.fillStyle=i%2?ADULT.hair:'#33242a';c.beginPath();c.ellipse(-62-i*3,-330+b+i*30,20,18,(i%2?-.4:.4),0,TAU);c.fill()}
  S(c,[[-46,-290+b],[30,-160],[140,-170+k*10]],mix(cl0,'#ffffff',.08),46);S(c,[[96,-168+k*10],[146,-172+k*10]],ADULT.skin,34);c.fillStyle=ADULT.skin;c.beginPath();c.ellipse(158,-168+k*10,26,17,.3,0,TAU);c.fill();c.restore()}
function friendMini(m,t,x,y,s,tu){actor(m,t,c=>{c.save();c.translate(x,y);c.scale(s,s);const L=FRIEND.cloth,D=mix(L,'#5a2f10',.35);
  for(const f of [-1,1]){P(c,[[f*18,-250],[f*78,-250],[f*66,-20],[f*22,-20]],'#d8cfbd');P(c,[[f*18,-24],[f*70,-24],[f*74,2],[f*14,2]],'#4a2a20')}
  P(c,[[-150,-560],[-146,-420,-150,-300,-164,-190],[0,-170,164,-190],[150,-300,146,-420,150,-560]],lg(c,-160,0,160,0,[0,mix(L,'#ffffff',.12)],[1,D]));
  for(const f of [-1,1]){S(c,[[f*146,-560],[f*166,-450,f*(150-(f>0?60*tu:0)),-372-(f>0?120*tu:0)]],f>0?D:L,50);c.fillStyle=FRIEND.skin;c.beginPath();c.ellipse(f*(148-(f>0?66*tu:0)),-342-(f>0?160*tu:0),18,27,0,0,TAU);c.fill()}
  const Q=friendMini.q||(friendMini.q=cv());clr(Q);Q.save();Q.setTransform(c.getTransform());head(Q,FRIEND,{yaw:.7*(1-tu)-.25*tu,gx:.6*(1-tu)-.5*tu,smile:.2+.75*tu,open:.3*tu,brow:.7*tu},0,-850,.52);Q.globalCompositeOperation='destination-out';Q.fillStyle=lg(Q,0,-600,0,-440,[0,'rgba(0,0,0,0)'],[1,'#000']);Q.fillRect(-600,-600,1200,900);Q.restore();c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(Q.canvas,0,0);c.restore();c.restore()},{rim:['#fff0c2',-8,5,.8,5]})}
function head2(c,x,y,k,st){c.save();c.beginPath();c.rect(x-300*k,y-420*k,600*k,420*k+268*k);c.clip();head(c,FRIEND,st,x,y,k);c.restore()}
let ST=null;const ALT={B:(m,t)=>SC[16][1](m,T['21']+3.2+t,1.0+t),C:(m,t)=>SC[7-1+0][1](m,T['10']+t*.8,.3+t)};
function frame(t){const v=window.OPEN;if(v&&t<4.9){clr(M);M.save();ALT[v](M,t);M.restore();grain(M,Math.round(t*30));return M.canvas}if(!ST)ST=SC.map(s=>s[0]());let i=ST.length-1;while(i>0&&t<ST[i])i--;clr(M);ECU(1);M.save();SC[i][1](M,t,t-ST[i]);M.restore();ECU(1);
  // dissolves on memory cuts; hard cuts elsewhere
  const X={1:.5,2:.6,5:.5,9:.35,14:.55,17:.4,19:.6,24:.45}[i];if(X&&t-ST[i]<X){const s=cv();s.drawImage(M.canvas,0,0);clr(M);M.save();SC[i-1][1](M,t,t-ST[i-1]);M.restore();ECU(1);M.save();M.globalAlpha=ss(0,X,t-ST[i]);M.drawImage(s.canvas,0,0);M.restore()}
  grain(M,Math.round(t*30));const end=DUR-t;if(t<.0)0;return M.canvas}
