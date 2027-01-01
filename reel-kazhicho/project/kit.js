const M=cv(),T={},E={};TL.forEach(x=>{T[x.id]=x.start;E[x.id]=x.end});
const PH=(id,k)=>{const x=TL.find(q=>q.id==id),w=x.text.split(' ');let n=0;for(let i=0;i<w.length;i++){if(n==k)return x.words[i][0];if(/[.…?]$/.test(w[i]))n++}return x.end};
const DUR=E['14']+5.0;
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
