// ---- shared set pieces ----
const LEDGE=[[-200,1450],[120,1440],[420,1452],[690,1440],[712,1470],[660,1540],[690,1640],[610,1800],[640,2100],[-200,2100]];
const LEDGEF=[[-200,1450],[120,1440],[420,1452],[760,1442],[1300,1450],[1300,2100],[-200,2100]];
// perspective torch field; lit(depth 0 near..1 far, col) -> 0..1
const FIELD=(()=>{const a=[];for(let r=0;r<24;r++){const z=1+r*.42,y=790+560/z,n=Math.ceil(4*z)+1;for(let i=-n;i<=n;i++)a.push({r,z,k:r/23,x:540+(i+(rnd(r*31+i)-.5)*.5)*205/z*1.05,y:y+rnd(r+i*7)*8/z,s:1/z,id:r*100+i})}return a.reverse()})();
function field(c,t,lit,o={}){const hor=790;const q=c.createLinearGradient(0,hor,0,1500);q.addColorStop(0,o.red?'#5a1c1c':'#1a2a56');q.addColorStop(1,'#04060f');c.fillStyle=q;c.fillRect(-300,hor,W+600,H);
 for(const f of FIELD){const l=lit(f);if(f.x<-60||f.x>W+60)continue;const s=f.s*.62;if(s>.13&&!o.nomen){const g=o.run?o.run(f):null;const x=f.x+(g?g.dx:0);if(!g||!g.hide)man(c,x,f.y,s*1.35,g?gait(g.dx/(s*1.35),110,.34,24,.28,30,6):P({hy:63}),{...roman(),col:l>.3?'#9d8f8a':'#2b3654',far:l>.3?'#6e625f':'#1d2540',dir:g&&g.dx<0?-1:1})}
  if(l>.01){const fl=.8+.2*Math.sin(t*11+f.id);const y=f.y-150*s;const X=f.x+(o.run?o.run(f).dx:0),far=.3+.7*cl(f.s*3.2);glow(c,'o',X,y,(7+165*f.s)*fl,l*.8*far);glow(c,'y',X,y,(3.5+38*f.s)*fl,l*(.45+.55*far))}}
 glow(c,o.red?'r':'b',540,hor,700,.22)}
const HERO={band:1};
const NB={lh:[-34,-30],rh:[34,-30]};
// ---- scenes ----
function S1(c,t){const z=kf(t,[[0,1.17],[1.1,1.13],[4,1.0]]),sk=shake(t,.5,9);
 c.save();cam(c,540,960-(z-1)*150+sk[1],z);sky(c,0,800);clouds(c,t,80);
 const pop=1+.05*Math.sin(cl(seg(t,3.35,3.8))*PI);moon(c,540,330,158*pop);const n=30+2970*Math.pow(seg(t,0,3.3),1.7);if(1)moonNum(c,540,330,158*pop,n>=2999?3000:Math.floor(n/10)*10,'SOLDIERS');
 field(c,t,f=>ss(seg(t,-.25+f.k*3.3,.0+f.k*3.3)));
 rock(c,LEDGE,'#24345f','#03040b','#8fb0f5',1440,2000);
 const x=kf(t,[[0,215],[.42,585,lin],[.8,640,eo]]),run=gait(x/2.5,120,.34,26,.3,32,6);
 let p=run;const wm=t*19,flail=P({hx:6,hy:56,ln:.42+.12*Math.sin(t*13),ht:-.2,lf:[-20,0],rf:[8,0],lh:[Math.sin(wm)*44,Math.cos(wm)*44],rh:[Math.sin(wm+2.5)*44,Math.cos(wm+2.5)*44]}),
 safe=P({hx:-9,hy:58,ln:-.22,ht:.35,lf:[-24,0],rf:[8,0],lh:[-26,30],rh:[24,28]}),look=P({hx:-4,hy:62,ln:.06,ht:.3,lf:[-20,0],rf:[8,0],lh:[-15,42],rh:[17,42]}),droop=P({hx:-6,hy:57,ln:.16,ht:.55,lf:[-20,0],rf:[8,0],lh:[6,46],rh:[16,46]});
 if(t>.5)p=mix(run,flail,ss(seg(t,.5,.62)));if(t>1.35)p=mix(flail,safe,bk(seg(t,1.35,1.62)));if(t>1.9)p=mix(safe,look,ss(seg(t,1.9,2.3)));if(t>3.45)p=mix(look,droop,ss(seg(t,3.45,3.95)));
 dust(c,x-20,1445,90,seg(t,.5,1.1));
 man(c,x,1446,2.5,p,{...HERO,t,wind:t<.6?1.6:.6});
 for(let i=0;i<5;i++){const q=t-.55-i*.05;if(q>0){c.fillStyle='#5f78b5';c.beginPath();c.arc(705+q*(60+i*36),1450-q*90+q*q*900,7-i,0,TAU);c.fill()}}
 c.restore();cap(c,'3,000 Romans|wanted him back.',t,1.5,4.7,610)}
function S2(c,t){const z=kf(t,[[0,1],[2.8,1.1]]);let sk=[0,0];for(let i=0;i<6;i++){const a=shake(t,.3+i*.17,9,.2);sk=[sk[0]+a[0],sk[1]+a[1]]}c.save();cam(c,540+sk[0],960+sk[1],z);sky(c,0,1300);clouds(c,t+5,150);moon(c,800,330,120);
 rock(c,[[-300,1400],[60,1080],[250,760],[390,520],[455,470],[520,492],[590,462],[660,520],[800,760],[1010,1060],[1400,1400]],'#2a3a6b','#080b1a','#7f9de0',460,1400);
 c.strokeStyle='#8a97bd';c.lineCap=c.lineJoin='round';const R=[[540,1330],[330,1190],[700,1050],[410,900],[620,770],[470,640],[540,500]];for(let i=0;i<6;i++){c.lineWidth=20-i*2.6;c.beginPath();c.moveTo(...R[i]);c.lineTo(...R[i+1]);c.stroke()}
 for(let i=0;i<4;i++)man(c,470+i*42,482,.42,P({hy:60+Math.abs(Math.sin(t*8+i))*7,lh:[-26,-26],rh:[26,-26]}),{noglow:1,band:i==1,t});
 c.fillStyle='#070a16';c.fillRect(-300,1330,1700,900);glow(c,'b',540,1330,700,.18);
 for(let i=0;i<7;i++){const T=.3+Math.min(i,5)*.17,k=seg(t,T-.28,T),x=60+i*160,up=ei(k),hit=Math.exp(-Math.max(0,t-T)*9)*(t>T?1:0);
  const y=1420;const sx=lerp(-60,0,ss(k));man(c,x+sx,y,2.15,P({hy:62-hit*9,lf:[-14,0],rf:[14,0],lh:[-22,26],rh:[14,lerp(-4,20,up)+hit*4]}),{...roman(),top:(q,j)=>{spear(q,j.lh[0],j.lh[1]+6);shield(q,j.rh[0]-4,j.rh[1]+4,1.02)},eyes:{y:.2}});dust(c,x+20,y,46,seg(t,T,T+.45),6)}
 c.restore();cap(c,'They blocked the|only road down.',t,.35,2.6,1530)}
function S3(c,t){const z=kf(t,[[0,1.02],[.8,1.1,bk],[2.2,1.12],[3.8,1.2]]);c.save();cam(c,540,1070-(z-1)*300,z);sky(c,0,1500);clouds(c,t+9,200);moon(c,600,640,330);
 rock(c,[[-300,1435],[300,1425],[720,1440],[1400,1428],[1400,2300],[-300,2300]],'#24345f','#03040b','#8fb0f5',1430,2000);glow(c,'o',1080,1500,520,.3+.05*Math.sin(t*9));
 const a=P({hy:61,ln:-.05,rh:[-12,40],lh:[-18,42]}),wind=P({hx:-3,hy:52,ln:-.25,ht:.1,lf:[-20,0],rf:[20,0],rh:[-24,34],lh:[-26,34]}),up=P({hx:3,hy:65,ln:-.08,ht:-.12,lf:[-20,0],rf:[20,0],rh:[25,-42],lh:[-24,24]}),see=P({hx:0,hy:62,ln:-.02,ht:-.1,lf:[-20,0],rf:[20,0],rh:[26,-30],lh:[-18,40]}),low=P({hx:0,hy:59,ln:.08,ht:.18,lf:[-20,0],rf:[20,0],rh:[31,22],lh:[-14,42]}),hide=P({hx:-3,hy:55,ln:.0,ht:.05,lf:[-14,0],rf:[14,0],rh:[-17,37],lh:[-15,37]});
 const p=kf(t,[[0,a],[.32,wind],[.55,up,bk],[1.35,up],[1.6,see],[2.05,see],[2.5,low],[2.85,low],[3.15,hide,bk]]);
 const ca=kf(t,[[.32,2.4],[.55,.12,bk],[2.05,.15],[2.5,1.2],[2.85,1.3],[3.15,2.9]]);
 const ex=kf(t,[[0,0],[.6,.4],[1.6,.8],[2.05,.8],[2.2,1],[3.1,1],[3.3,0]]),ey=kf(t,[[0,0],[.6,-.5],[1.35,-.5],[1.6,-.7],[2.05,-.7],[2.2,.8],[3.0,.7],[3.3,0]]);
 const bl=(Math.abs(t-1.95)<.05||Math.abs(t-3.45)<.05)?0.05:1;
 man(c,500,1432,4.6,p,{...HERO,t,wind:.7,eyes:{x:ex,y:ey,o:bl,s:kf(t,[[2.05,1],[2.3,1.25],[3.1,1.25],[3.3,1]]),m:t<2.05?'s':t<3.2?'o':'f'},back:(q,j)=>{if(t>2.98)cleaver(q,...j.rh,ca,1.15)},top:(q,j)=>{if(t>.36&&t<=2.98){cleaver(q,...j.rh,ca,1.15);if(t>.55&&t<1.1){const g=seg(t,.55,1.1);burst(q,j.rh[0]+8,j.rh[1]-36,46,g,4);glow(q,'w',j.rh[0]+8,j.rh[1]-36,40,Math.sin(g*PI))}}}});
 c.restore();cap(c,'His weapon?|A kitchen knife.',t,.62,2.9,1545)}
function S4(c,t){const cy=kf(t,[[0,960],[.95,960],[1.6,1330,ss],[4.4,1390]]),z=kf(t,[[0,1.05],[1.6,1.12],[2.9,1.35],[4.4,1.45]]),sk=shake(t,1.58,16,.4);c.save();cam(c,kf(t,[[0,500],[1.6,590],[4.4,600]])+sk[0],cy+sk[1],z);sky(c,0,1500);clouds(c,t+3,100);moon(c,985,1240,125);
 // valley glow
 glow(c,'o',900,2150,900,.28);for(let i=0;i<60;i++)glow(c,'o',200+rnd(i)*1100,1880+rnd(i+60)*260,14+rnd(i+4)*16,.6+.3*Math.sin(t*8+i));
 rock(c,[[-400,1010],[200,1000],[470,1006],[486,1040],[400,1110],[360,1260],[395,1420],[330,1600],[370,1800],[300,2500],[-400,2500]],'#2a3b6c','#070a18','#8fb0f5',1000,2100);
 const A=[474,1008],S=2.5;let fx,fy,rot=0,p,hang=t>1.55;
 const trip=.72;
 if(t<trip){fx=lerp(110,392,t/trip);fy=1004;p=gait(fx/S,92,.5,15,-.06,20)}
 else if(!hang){const k=seg(t,trip,1.55);fx=lerp(392,640,k);fy=1004-150*Math.sin(cl(k*1.6)*PI/1.6*1.0)*(1-k)+lerp(0,345,k*k);rot=lerp(0,PI,ss(k));const w=t*20;p=P({hy:58,lf:[-18+Math.sin(w)*10,8],rf:[16,4+Math.sin(w)*10],lh:[Math.sin(w)*40,Math.cos(w)*40],rh:[-Math.sin(w)*40,-Math.cos(w)*40]})}
 else{const q=t-1.55,th=.38*Math.exp(-q*.75)*Math.cos(q*3.6)+.05,L=355+55*Math.exp(-q*4)*Math.sin(q*16);fx=A[0]+18+Math.sin(th+.12)*L;fy=A[1]+Math.cos(th+.12)*L;rot=PI-th;
  const sw=Math.sin(q*3.6-.7)*18*Math.exp(-q*.7),dang=P({hy:64,ln:sw*.006,lf:[0,1],rf:[26,-26],lh:[-20+sw,-43],rh:[20+sw,-43]}),pt=P({hy:62,ln:.12,ht:.25,lf:[0,1],rf:[26,-26],lh:[-20,-40],rh:[20,16+Math.sin(t*22)*5*(t>3.1)]});p=mix(dang,pt,bk(seg(q,1.55,1.85)))}
 // vine: grows over ledge
 const V=hang?[A,[A[0]+14,A[1]+90],[lerp(A[0],fx,.6),lerp(A[1],fy,.6)],[fx,fy]]:[A,[lerp(A[0],fx,.4)+10,Math.max(A[1],fy)+50],[lerp(A[0],fx,.75),Math.max(1010,fy+20)],[fx,fy]];
 vine(c,[[150,1000],[240,990],[330,1001],[420,992],A],8);if(t>trip-.02)vine(c,V,8);else vine(c,[[380,1002],[405,968],[430,1002]],8);
 const q=t-1.55;man(c,fx,fy,S,p,{...HERO,t,rot,wind:.9,ebL:hang?-1:1,ebR:hang?-1:1,eyes:t>.7?{s:q<1.1?1.3:q<1.55?1:1.2,y:q<1.1?.5:q<1.5?0:-.9,x:q>1.1&&q<1.5?.7:0,o:Math.abs(q-1.3)<.06?.05:1,m:q<1.1?'o':q>1.8?'s':'f'}:{x:-.7,y:.2}});
 dust(c,A[0],A[1],90,seg(t,1.55,2.1));
 if(t>3.45){const hy=fy+148*S,hx=fx;burst(c,hx+30,hy,170,seg(t,3.45,4.0),10,'255,236,150');glow(c,'y',hx,hy,190,.7*Math.sin(seg(t,3.45,4.4)*PI))}
 c.restore();cap(c,'Then he tripped|on a vine.',t,1.75,3.5,230)}
function S5(c,t){c.save();const z=kf(t,[[0,1.12],[3.1,1]]);cam(c,540,960,z);const k=t/3.1;sky(c,0,1500);clouds(c,t*14,120);moon(c,lerp(-60,1140,k),520-Math.sin(k*PI)*240,120);
 rock(c,[[-300,1395],[300,1388],[720,1400],[1400,1390],[1400,2300],[-300,2300]],'#24345f','#03040b','#8fb0f5',1390,2000);
 const X=[205,520,835];
 X.forEach((x,i)=>{const w=t*17+i*1.9,b=Math.sin(w);man(c,x,1392,2.75,P({hx:-10,hy:34+Math.abs(b)*2.5,ln:.42+b*.05,ht:.25+b*.08,lf:[-32,0],rf:[16,0],lh:[26+b*9,20+Math.cos(w)*13],rh:[34-b*9,22-Math.cos(w)*13]}),{band:i==1,t,wind:.6,eyes:{x:.7,y:.7}});});
 const len=ei(seg(t,-.6,2.9))*1180,x0=-40;if(len>10){const wy=x=>1318+Math.sin(x*.012+t*9)*7;const pt=dy=>{const a=[];for(let x=x0;x<=x0+len;x+=70)a.push([x,wy(x)+dy]);a.push([x0+len,wy(x0+len)+dy+6]);return a};for(let x=x0+35;x<x0+len;x+=70)vine(c,[[x,wy(x)-4],[x+3,wy(x)+58]],7);const a=pt(-6),b=pt(60);if(a.length>1){vine(c,a,9);vine(c,b,9)}}
 for(let i=0;i<16;i++){const p=(t*1.5+rnd(i))%1;leaf(c,150+rnd(i+4)*800+Math.sin(p*6+i)*50,1300-Math.sin(p*PI)*240*rnd(i+8)+p*60,p*9+i,1.6*(1-p))}
 c.restore();cap(c,'So they wove|ladders out of vines.',t,.2,2.9,1545)}
// ladder climbing in world space: limbs lock on rungs
const RG=74,CY=RG*2;
function climb(d,s,o=0){const lk=(off)=>{const u=(d+off)/CY,k=Math.floor(u),f=u-k;return k*CY+CY*ss((f-.62)/.38)-off-d+CY*.31};const g=v=>v/s;return P({hx:-9,hy:0,ln:-.05,lf:[6,g(lk(0))+58-CY*0/s],rf:[14,g(lk(RG))+58],lh:[17,g(lk(RG))-26],rh:[23,g(lk(0))-26],ht:.1+o})}
function S6(c,t){const S=2.6,G0=3380;
 const d=kf(t,[[0,420],[3.3,2060,x=>x*x*.55+x*.45],[3.62,2470,x=>x*x],[8.1,2470],[8.5,3000,x=>x*x],[9.4,3000]]);
 const cy=kf(t,[[0,420],[3.3,2000,x=>x*x*.5+x*.5],[3.8,2560,eo],[4.3,2600],[4.75,2860,ss],[9.4,2900]]),z=kf(t,[[0,.95],[3.3,1.08],[3.8,1.1],[4.3,1.1],[4.75,.95],[5.4,1.0],[7.2,1.06],[9.4,1.06]]),sk=shake(t,3.66,18,.4);
 c.save();c.save();c.translate(0,-cy*.12);sky(c,0,1900);c.restore();clouds(c,t,200);moon(c,860,430-cy*.05,140);cam(c,560+sk[0],cy+sk[1],z);
 glow(c,'b',900,cy,900,.18);
 const wall=[[-600,-600]];for(let i=0;i<34;i++)wall.push([350+rnd(i*3)*90-(i%5==0?50:0),-400+i*115]);wall.push([330,G0],[-600,G0]);rock(c,wall,'#33467e','#0b1023','#86a6ee',-400,G0);
 c.strokeStyle='#1a2547';c.lineWidth=6;for(let i=0;i<46;i++){const y=-200+rnd(i)*3500,x=-80+rnd(i+9)*370;c.beginPath();c.moveTo(x,y);c.lineTo(x+50+rnd(i)*50,y+30);c.lineTo(x+70,y+90);c.stroke()}
 rock(c,[[-600,G0],[300,G0-6],[800,G0+4],[1800,G0-4],[1800,G0+900],[-600,G0+900]],'#1f2d56','#03040b','#8fb0f5',G0,G0+700);
 const sway=y=>Math.sin(t*1.7+y*.0016)*9+(t>3.6&&t<5?Math.sin((t-3.6)*13)*22*Math.exp(-(t-3.6)*2.6)*cl(y/2500):0),LX=520,end=t>3.3?2350:3330;
 const cut=t>3.3;const side=(dx,y0=-300,y1=3330)=>{const a=[];for(let y=y0;y<=y1;y+=150)a.push([LX+dx+sway(y),y]);return a};
 for(let y=0;y<3330;y+=RG){if(cut&&y>2060&&y<2400)continue;vine(c,[[LX-36+sway(y),y],[LX+36+sway(y),y+3]],7)}vine(c,side(-36),8);if(cut){vine(c,side(36,-300,2110),8);vine(c,side(36,2400),8)}else vine(c,side(36),8);
 // friends above
 for(const i of[1,2,3]){const fd=Math.min(d,2060)-i*430+Math.sin(i)*20-(t>3.6?0:0);man(c,LX-6+sway(fd),fd,S,climb(fd,S,t>3.7?.6:0),{t,band:0})}
 let p,rot=0,x=LX-6+sway(d),y=d,o={...HERO,t,wind:t>3.3&&t<3.7?1.7:.7};
 const w=t*24,fl=P({hx:0,hy:0,ln:-.2,lf:[-14+Math.sin(w)*12,56],rf:[18-Math.sin(w)*12,50],lh:[-34,-28+Math.sin(w)*14],rh:[34,-30-Math.sin(w)*14]});
 const hangP=(q=>P({hx:-4,hy:0,ln:.06+Math.sin(q*9)*.16*Math.exp(-q*2),lf:[-8+Math.sin(q*9)*16*Math.exp(-q*2),63],rf:[8+Math.sin(q*9-.5)*16*Math.exp(-q*2),62],lh:[20,-46],rh:[4,44]}))(t-3.66);
 const br=P({hx:0,hy:0,ln:.95,ht:-.1,lf:[-58,20],rf:[-46,42],lh:[-2,-47],rh:[42,-22]});
 if(t<3.3)p=climb(d,S);else if(t<3.62)p=mix(climb(2060,S),fl,ss(seg(t,3.3,3.4)));else if(t<4.95)p=mix(fl,hangP,ss(seg(t,3.62,3.72)));else if(t<7.75)p=mix(hangP,br,bk(seg(t,4.95,5.1)));else if(t<8.1)p=mix(br,hangP,ss(seg(t,7.75,8.0)));else p=mix(hangP,fl,ss(seg(t,8.1,8.2)));
 const brk=seg(t,4.95,5.1)*(1-seg(t,7.75,7.9));
 if(brk>0)o.top=(q,j)=>{for(const[k,n]of[['lh',0],['rh',1],['lf',2],['rf',3]])for(let m=0;m<4;m++)leaf(q,...j[k],m*1.35+n+Math.sin(t*3)*.08,1.15*brk);leaf(q,j.hd[0],j.hd[1]-15,.2,1.4*brk)};
 const gl=t<5.3?0:t<6.7?1:0;
 o.eyes=t>3.3?{s:t<4.9?1.35:1.1,x:t>5&&t<7.7?.9:.2,y:t>4.4?.8:0,m:t<3.7?'o':'f',o:Math.abs(t-6.35)<.06?.05:1}:0;
 if(t>8.5){const q=t-8.5,ld=Math.exp(-q*7);y=G0-0;x=LX+90;p=P({hy:62-26*ld-(q<.02?0:0),ln:.35*ld,lf:[-20,0],rf:[20,0],lh:[-20,40-20*ld],rh:[20,40-20*ld],ht:-.1});if(q>.35)p=mix(p,P({hy:60,ln:0,ht:.5,lf:[-20,0],rf:[20,0],lh:[-14,42],rh:[14,42]}),ss(seg(q,.35,.6)));o.eyes={x:.4,m:'s'};}
 else if(t>8.1){x+=ss(seg(t,8.1,8.5))*90;y=lerp(2470,G0-62*S,seg(t,8.1,8.5)**2)}
 man(c,x,y,S,p,o);dust(c,x,G0,110,seg(t,8.5,9.1));
 // broken rung
 if(t>3.3&&t<4.45){const q=t-3.3,yy=Math.min(2100+q*300+q*q*830,G0-8);c.save();c.translate(560+q*110,yy);c.rotate(q*9);vine(c,[[-34,0],[34,3]],8);c.restore()}dust(c,690,G0,50,seg(t,4.35,4.8),6);
 // guard
 if(t>2.6){const leave=t>7.0,gx=leave?860+(t-7.0)*300:860,shr=Math.sin(seg(t,6.45,6.95)*PI);const lookUp=ss(seg(t,4.7,4.95))*(1-ss(seg(t,6.3,6.5)));
  let gp=leave?gait((gx-860)/2.5,86,.52,14,.05,18):P({hy:62+Math.sin(t*2.4)*.8,ln:-.12*lookUp,ht:-.55*lookUp,lh:[-16-10*shr,42-26*shr],rh:[20+12*shr,26-10*shr]});
  man(c,gx,G0,2.5,gp,{...roman(),dir:leave||t<4.62?1:-1,eyes:{x:.8,y:-.8*lookUp,s:1.1,m:lookUp>.5?'o':'f',o:Math.abs(t-5.75)<.07?.05:1},top:(q,j)=>{spear(q,j.rh[0],j.rh[1],.08,170)}});glow(c,'o',gx+40,G0-150,420,.3+.04*Math.sin(t*13))}
 flame(c,1010,G0-120,46,t,4,14);c.strokeStyle='#4a3a2c';c.lineWidth=12;c.beginPath();c.moveTo(1010,G0);c.lineTo(1010,G0-110);c.stroke();
 c.restore();{const k=.8*ss(seg(t,.35,.55))*ss(seg(t,2.95,2.7));c.save();c.globalAlpha=k;c.drawImage(SHADE,110,1370,860,300);c.restore()}cap(c,'Down the side|nobody watched.',t,.35,2.9,1500);cap(c,'Almost nobody.',t,4.75,6.4,1620)}
function S7(c,t){const sk=shake(t,2.72,14,.3),z=kf(t,[[0,1],[2.4,1.08],[2.72,1.22,bk],[4,1.24]]);c.save();cam(c,520+sk[0],1010+sk[1],z);sky(c,0,1500);clouds(c,t+2,200);moon(c,820,420,130);
 const wl=[[-400,-300]];for(let i=0;i<16;i++)wl.push([190+rnd(i*5)*60,-300+i*110]);wl.push([170,1405],[-400,1405]);rock(c,wl,'#33467e','#10172f','#86a6ee',-200,1405);
 for(let y=-100;y<1330;y+=RG)vine(c,[[262,y],[334,y+3]],7);const sd=x=>Array.from({length:12},(_,i)=>[x+Math.sin(t*1.5+i*.4)*6,-160+i*136]);vine(c,sd(262),8);vine(c,sd(334),8);
 const it=[[.62,655,.12],[1.12,385,-.2],[1.34,770,.3],[1.52,880,-.1],[1.68,440,.25]];
 it.forEach(([T,x,a],i)=>{if(t<T-.35)return;const k=seg(t,T-.35,T),w=t>T?Math.sin((t-T)*50)*.2*Math.exp(-(t-T)*7):0,y=lerp(-200,1330,k*k);cleaver(c,x,y,PI+a*(k)+w+(1-k)*7,2.7);dust(c,x,1400,44,seg(t,T,T+.4),6)});
 rock(c,[[-400,1405],[500,1398],[1500,1406],[1500,2300],[-400,2300]],'#1f2d56','#03040b','#8fb0f5',1400,2000);
 const cx=530,up=P({hy:62,ln:-.12,ht:-.45,lf:[-16,0],rf:[16,0],lh:[-30,-28],rh:[34,-26]}),jump=P({hx:-6,hy:58,ln:-.3,ht:.3,lf:[-24,0],rf:[-2,-30],lh:[-36,-14],rh:[36,-10]}),stiff=P({hy:65,ln:0,ht:0,lf:[-4,0],rf:[4,0],lh:[-9,46],rh:[9,46]}),rel=P({hy:60,ln:.03,ht:.1,lf:[-15,0],rf:[15,0],lh:[-16,43],rh:[16,43]});
 let p=kf(t,[[0,up],[.6,up],[.7,jump,eo],[.98,jump],[1.12,stiff,eo],[2.05,stiff],[2.3,rel]]),e={s:1.1,y:-.9,m:'s'},sy=1,sx=1,rot=0;
 if(t>.62)e={s:1.45,x:.5,y:.8,m:'o'};if(t>1.1)e={s:1.45,x:Math.sin(t*16),y:.4,m:'f'};if(t>2.05)e={s:1,o:t<2.4?.12:1,y:t>2.45?-.3:0,m:'s'};
 if(t>2.72){const q=t-2.72,h=Math.exp(-q*8);sy=1-.38*h*Math.cos(q*26);sx=1+.25*h;rot=Math.sin(q*6)*.09*seg(q,.1,.4);e={s:1.2,x:Math.sin(q*9)*.8,y:Math.cos(q*9)*.5,m:'f'};p=mix(rel,P({hy:58,ln:.1,ht:.25*Math.sin(q*6),lf:[-20,0],rf:[20,0],lh:[-20,40],rh:[34,-8]}),ss(seg(q,.5,.8)))}
 man(c,cx,1402,3.2,p,{...HERO,t,wind:.5,sy,sx,rot,eyes:e});
 const hy=1402-3.2*147;if(t>2.3){if(t<2.72){const k=seg(t,2.35,2.72);pan(c,cx,lerp(-200,hy-28,k*k),k*12,2.9)}else{const q=t-2.72,yy=Math.min(hy-28-q*620+q*q*1500,1375);pan(c,cx+Math.min(q,.95)*330,yy,12+Math.min(q,.95)*14,2.9)}}
 burst(c,cx,hy-10,190,seg(t,2.72,3.1),9);if(t>2.95)for(let i=0;i<3;i++){const a=t*6+i*TAU/3;glow(c,'y',cx+Math.cos(a)*84,hy-46+Math.sin(a)*22,26,.95);c.fillStyle='#ffe27a';c.beginPath();c.arc(cx+Math.cos(a)*84,hy-46+Math.sin(a)*22,8,0,TAU);c.fill()}
 c.restore();cap(c,'The last man|dropped the weapons.',t,.15,2.35,1545)}
function S8(c,t){const z=kf(t,[[0,1],[2.35,1.06],[2.75,1.5,eo],[3.7,1.62],[4.3,1.68]]),fx=kf(t,[[0,540],[2.35,560],[2.75,700,eo],[4.4,705]]),fy=kf(t,[[0,960],[2.35,980],[2.75,1190,eo],[4.4,1200]]);c.save();cam(c,fx,fy,z);sky(c,0,1300);clouds(c,t+7,150);moon(c,220,390,125);
 rock(c,[[-300,1300],[-100,1130],[60,950],[190,860],[330,870],[480,1010],[700,1180],[950,1300]],'#202e5a','#0c1226','#5f7dc4',850,1300);
 c.fillStyle='#0b1022';c.fillRect(-300,1290,1700,900);tent(c,560,1310,1.15);tent(c,890,1316,1.4);glow(c,'o',720,1300,560,.4);
 rock(c,[[-300,1405],[500,1400],[1500,1406],[1500,2300],[-300,2300]],'#1f2d56','#03040b','#8fb0f5',1400,2000);
 for(let i=0;i<3;i++)man(c,90+i*165,1403,2.55,P({hy:62+Math.sin(t*2.2+i)*.8,ht:-.06,lh:[-14,42],rh:[20,24]}),{...roman(),dir:-1,eyes:{x:.9,m:'f'},top:(q,j)=>spear(q,j.rh[0],j.rh[1],.05,180)});
 const trn=t>2.35,gx=585;const gp=trn?mix(P({hy:62,lh:[-14,42],rh:[20,24]}),P({hy:65,ln:-.13,ht:.02,lf:[-14,0],rf:[14,0],lh:[-22,38],rh:[24,28]}),bk(seg(t,2.35,2.55))):P({hy:62+Math.sin(t*2.2+3)*.8,ln:(t>1.5&&t<1.62||t>1.88&&t<2)?-.05:0,lh:[-14,42],rh:[20,24]});
 man(c,gx,1403,2.55,gp,{...roman(),dir:trn?1:-1,helmY:t>3.65?-Math.abs(Math.sin(seg(t,3.65,3.95)*PI))*26:0,eyes:{x:trn?.6:.9,s:trn?1.45:1,m:trn?(t>3.6?'o':'f'):'f',o:Math.abs(t-3.05)<.06?.05:1},top:(q,j)=>spear(q,j.rh[0],j.rh[1]+(t>3.6?ei(seg(t,3.6,3.9))*30:0),.05+(t>3.6?ei(seg(t,3.6,4))*1.4:0),180)});
 const hx=kf(t,[[0,1120],[1.35,752,lin]]),wk=(q=>({...q,hy:q.hy-9,ln:.32,ht:-.1,lh:[14,10],rh:[26,6]}))(gait((1120-hx)/2.55,70,.62,24,.3,0,5));const st=P({hy:61,ln:.1,lf:[-14,0],rf:[14,0],lh:[-12,42],rh:[20,30]});
 let hp=wk;if(t>1.35){hp=mix(wk,st,ss(seg(t,1.35,1.5)));const tap=Math.max(0,Math.sin(cl((t-1.42)/.2)*PI))+Math.max(0,Math.sin(cl((t-1.8)/.2)*PI));hp=mix(hp,P({hy:61,ln:.22,lf:[-14,0],rf:[14,0],lh:[-12,42],rh:[47,-2]}),cl(tap))}
 if(t>2.4)hp=mix(st,P({hy:64,ln:-.08,lf:[-8,0],rf:[8,0],lh:[-10,45],rh:[10,45]}),bk(seg(t,2.4,2.55)));if(t>3.0)hp=mix(hp,P({hy:63,ln:-.03,ht:.1,lf:[-8,0],rf:[8,0],lh:[-12,44],rh:[30+Math.sin(t*19)*9,-30]}),bk(seg(t,3.0,3.15)));
 for(const i of[1,2]){const q=kf(t,[[0,1120+i*170],[1.7,770+i*125,lin]]);const w=gait((1120+i*170-q)/2.4,70,.62,22,.25,0,5);man(c,q,1403,2.4,t<1.7?{...w,rh:[24,14]}:P({hy:56,ln:.2,lf:[-18,0],rf:[14,0],rh:[26,4],lh:[-14,36]}),{dir:-1,t,eyes:{x:.7,s:t>2.4?1.3:1},top:(c2,j)=>cleaver(c2,...j.rh,.3,1)})}
 man(c,hx,1403,2.55,hp,{...HERO,t,dir:-1,wind:.5,eyes:{x:.7,s:t>2.4?1.3:1,m:t>3?'s':'f',o:Math.abs(t-2.85)<.05?.05:1}});
 burst(c,640,1190,60,seg(t,1.5,1.72),5);burst(c,640,1190,60,seg(t,1.88,2.1),5);
 flame(c,700,1400,52,t,3,12);
 c.restore();cap(c,'Rome was watching|the wrong way.',t,.15,2.2,1545);
 if(t>4.12){c.fillStyle=`rgba(255,240,220,${seg(t,4.12,4.3)})`;c.fillRect(0,0,W,H)}}
function S9(c,t){const sk=shake(t,0,26,.8),z=kf(t,[[0,1.18],[.8,1.08,eo],[4.3,1]]);c.save();cam(c,540+sk[0],960+sk[1],z);const red=kf(t,[[0,.6],[1.4,1]]);sky(c,red,800);clouds(c,t*2,180,1);moon(c,540,330,158,red*.75);const n=3000*(1-Math.pow(seg(t,.35,3.1),1.25));moonNum(c,540,330,158,t>3.1?0:Math.floor(n/10)*10,'SOLDIERS');
 field(c,t,f=>1-ss(seg(t,.3+(1-f.k)*0+f.k*2.4,.6+f.k*2.4)),{red:1,run:f=>{const T=.1+f.k*2.0+rnd(f.id)*.25,q=Math.max(0,t-T),d=f.x<540?-1:1;return{dx:d*q*q*620*f.s+d*q*260*f.s,hide:0}}});
 for(let i=0;i<11;i++){const zz=1+(i%4)*1.1,y=800+560/zz,x=540+((i*.618)%1-.5)*1500/Math.sqrt(zz),s=.95/zz+.12;const T=i*.13;tent(c,x,y,s*1.5,1);if(t>T)flame(c,x,y-20*s,185*s*bk(seg(t,T,T+.5)),t,i*13,17)}
 embers(c,t,46,-50,1650,1180,1500,2);
 // foreground stampede
 for(let i=0;i<7;i++){const T=.15+i*.36,q=t-T;if(q<0)continue;const d=i%2?-1:1,x=(d>0?-160:1240)+d*q*(760+rnd(i)*160),s=2.3+rnd(i+3)*.4;if(x<-260||x>1340)continue;man(c,x,1470+i%3*18,s,{...gait(q*(760+rnd(i)*160)/s,150,.33,30,.34,0,7),lh:[-26+Math.sin(q*22)*12,-34],rh:[28+Math.sin(q*20)*12,-32]},{...roman(),dir:d,helmR:Math.sin(q*18)*.16,helmY:-Math.abs(Math.sin(q*13))*5,eyes:{x:.7,s:1.35,m:'o'}});dust(c,x-d*60,1475,60,(q*3)%1,5)}
 // hero gives chase with the pan
 if(t>2.75){const q=t-2.75,x=-160+q*860;man(c,x,1480,2.6,{...gait(x/2.6,150,.33,30,.3,30,7),rh:[14,-44+Math.sin(q*20)*8]},{...HERO,t,wind:1.7,eyes:{x:.8,m:'s'},top:(c2,j)=>pan(c2,j.rh[0]+4,j.rh[1]-46,-PI/2-PI*0+PI,1.1)});dust(c,x-60,1480,60,(q*3)%1,5)}
 c.restore();cap(c,'They ran.',t,1.0,2.9,610);if(t<.28){c.fillStyle=`rgba(255,240,220,${1-seg(t,0,.28)})`;c.fillRect(0,0,W,H)}}
function S10(c,t){const N=2.55,sk=shake(t,N,8,.5),z=kf(t,[[0,1.12],[2.2,1.06],[4.2,1.08],[5.05,1.17]]);c.save();cam(c,540+sk[0],960-(z-1)*150+sk[1],z);const red=kf(t,[[0,.55],[2.2,0]]);sky(c,red,800);clouds(c,t,80,red);moon(c,540,330,158,red*.6);if(t>N+.1)moonNum(c,540,330,158,Math.floor(40000*Math.pow(seg(t,N+.1,N+1.7),1.5)/100)*100,'SOLDIERS');
 field(c,t,f=>t<N?0:ss(seg(t,N+(1-f.k)*1.5,N+.25+(1-f.k)*1.5)),{nomen:t<N});
 if(t<N)for(let i=0;i<6;i++){c.globalAlpha=1-seg(t,1.7,N);const y=880+rnd(i)*230,b=(y-790)/200;tent(c,90+i*185,y,.35+b*.4,0);flame(c,90+i*185,y-15,(45+b*60)*(1-seg(t,1.4,N)),t,i*5,12);c.globalAlpha=1}
 rock(c,LEDGEF,'#24345f','#03040b','#8fb0f5',1440,2000);
 const q=t-N,run=t>4.35;
 const ch=(i)=>{const b=Math.abs(Math.sin(t*6.5+i*1.3));return P({hy:58+b*7,lf:[-14,-b*18],rf:[14,-b*18],hx:0,lh:[-24,-36-b*6],rh:[24,-36-b*6]})};
 const fr=P({hy:63,ht:.1,lf:[-10,0],rf:[10,0],lh:[-14,44],rh:[14,44]});
 [250,850].forEach((x,i)=>{let p=mix(ch(i),fr,ss(seg(q,.25,.4)));const T=1.45+(1-i)*.16;let X=x,dr=i?-1:1;if(q>T){const d=(q-T);X=x+d*d*900+d*300;p=gait((X-x)/2.4,125,.34,26,.32,32,6);dr=1}else if(q>.75)dr=i?-1:1;man(c,X,1447,2.4,p,{t,dir:dr,eyes:{x:.5,y:q>.25&&q<.8?-.5:0,s:q>.25?1.35:1,m:q>.25?'o':'s'}});if(i==0&&q<T||i&&q<T);});
 const pose=P({hy:62,ln:-.12,lf:[-22,0],rf:[22,0],lh:[-19,20],rh:[19,20]}),sag=P({hy:59,ln:.1,ht:.3,lf:[-22,0],rf:[22,0],lh:[-8,45],rh:[14,45]}),fix=P({hy:62,ln:0,ht:-.1,lf:[-22,0],rf:[22,0],lh:[-10,42],rh:[24,-24]});
 let p=kf(q,[[.3,pose],[.6,sag],[1.1,sag],[1.35,fix,bk],[1.62,fix]]),X=560;let hY=kf(q,[[.35,-2],[.5,17,bk],[1.12,17],[1.32,-6,bk]]);const T=1.68;if(q>T){const d=q-T;X=560+d*d*1100+d*330;p=gait((X-560)/2.6,125,.34,28,.34,34,6)}
 man(c,X,1448,2.6,p,{...HERO,t,wind:q>T?1.7:.6,helm:1,helmY:hY,helmR:q>T?Math.sin(t*26)*.1:.05,eyes:{y:q>1.2?-.2:0,x:q>.0&&q<.35?0:.3,s:q>1.3?1.45:1,m:q<.3?'s':'o'}});if(q>T)dust(c,X-60,1450,80,((q-T)*3)%1,6);
 c.restore();cap(c,'Mount Vesuvius,|73 BC.',t,.2,2.2,610);cap(c,'So Rome sent more.',t,N+.35,N+2.35,610)}
const SC=[[S1,5],[S2,2.8],[S3,3.8],[S4,4.4],[S5,3.1],[S6,9.4],[S7,3.9],[S8,4.3],[S9,4.3],[S10,5.05]];
let acc=0;const TL=SC.map(([f,d])=>{const o={f,a:acc,d};acc+=d;return o});const DUR=acc;
function frame(c,T){const s=TL.find(s=>T<s.a+s.d-1e-6)||TL.at(-1);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.fillStyle='#04070f';c.fillRect(0,0,W,H);c.save();s.f(c,T-s.a);c.restore();c.drawImage(VIG,0,0);const g=Math.floor(T*30)%4;c.save();c.scale(g&1?-1:1,g&2?-1:1);c.drawImage(GRAIN,g&1?-W:0,g&2?-H:0,W,H);c.restore()}
