// ---------- helpers ----------
const W=1080,H=1920,TAU=Math.PI*2;
const lerp=(a,b,t)=>a+(b-a)*t, cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const osc=(t,f,p=0)=>Math.sin((t*f+p)*TAU);
const wob=(t,s=0)=>.5*osc(t,.23,s)+.3*osc(t,.41,s*2.3)+.2*osc(t,.67,s*.7);
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function cv(w=W,h=H){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:false});x.lineCap='round';x.lineJoin='round';return x}
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
const mix=(a,b,t)=>{a=hex(a);b=hex(b);return '#'+a.map((v,i)=>Math.round(lerp(v,b[i],t)).toString(16).padStart(2,'0')).join('')};
const rgba=(h,a)=>{h=hex(h);return `rgba(${h[0]},${h[1]},${h[2]},${a})`};
function lg(c,x0,y0,x1,y1,...s){const g=c.createLinearGradient(x0,y0,x1,y1);s.forEach(([o,k])=>g.addColorStop(o,k));return g}
function rg(c,x,y,r,...s){const g=c.createRadialGradient(x,y,0,x,y,r);s.forEach(([o,k])=>g.addColorStop(o,k));return g}
function P(c,pts,fill,close=true){c.beginPath();c.moveTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length;i++){const p=pts[i];p.length==2?c.lineTo(...p):p.length==4?c.quadraticCurveTo(...p):c.bezierCurveTo(...p)}if(close)c.closePath();if(fill){c.fillStyle=fill;c.fill()}}
function S(c,pts,col,w){P(c,pts,null,false);c.strokeStyle=col;c.lineWidth=w;c.stroke()}
function glow(c,x,y,r,col,a=1,op='screen'){c.save();c.globalCompositeOperation=op;c.fillStyle=rg(c,x,y,r,[0,rgba(col,a)],[.4,rgba(col,a*.35)],[1,rgba(col,0)]);c.fillRect(x-r,y-r,2*r,2*r);c.restore()}
// painterly pass: re-lays every static layer as thousands of brush strokes
function paint(src,seed=1,sizes=[46,24,12],jit=16,keepAlpha=true){
  const w=src.canvas.width,h=src.canvas.height,d=src.getImageData(0,0,w,h).data,o=cv(w,h),r=rng(seed);
  o.drawImage(src.canvas,0,0);
  for(const s of sizes){const n=w*h/(s*s)*2.1;
    for(let i=0;i<n;i++){const x=r()*w|0,y=r()*h|0,k=(y*w+x)*4;if(d[k+3]<200)continue;
      const L=(X,Y)=>{X=cl(X,0,w-1)|0;Y=cl(Y,0,h-1)|0;const q=(Y*w+X)*4;return d[q]+d[q+1]+d[q+2]};
      const gx=L(x+6,y)-L(x-6,y),gy=L(x,y+6)-L(x,y-6),m=Math.hypot(gx,gy);
      if(s>30&&m>90)continue;
      const a=m>14?Math.atan2(gy,gx)+Math.PI/2:(Math.sin(x*.004+seed)+Math.cos(y*.005))*1.1,j=(r()-.5)*jit*2;
      const len=s*(1+r()*1.3),cx=Math.cos(a)*len/2,cy=Math.sin(a)*len/2,b=(r()-.5)*s*.5;
      o.strokeStyle=`rgba(${d[k]+j|0},${d[k+1]+j|0},${d[k+2]+j*.8|0},${.35+r()*.4})`;o.lineWidth=s*(.35+r()*.4);
      o.beginPath();o.moveTo(x-cx,y-cy);o.quadraticCurveTo(x+b,y-b,x+cx,y+cy);o.stroke()}}
  if(keepAlpha){o.globalCompositeOperation='destination-in';o.filter='blur(1px)';o.drawImage(src.canvas,0,0);o.filter='none';o.globalCompositeOperation='source-over'}
  return o.canvas}
const _L={};function layer(name,fn,o={}){if(!_L[name]){const c=cv(o.w||W,o.h||H);fn(c);_L[name]=o.raw?c.canvas:paint(c,o.seed||name.length*7+1,o.sizes,o.jit)}return _L[name]}
// brush texture used over moving characters ("boils" on 8s like hand-painted cels)
function texture(){return layer('tex',c=>{const r=rng(9);c.fillStyle='#808080';c.fillRect(0,0,W,H);for(let i=0;i<9000;i++){const x=r()*W,y=r()*H,a=.6+(r()-.5)*1.1,l=20+r()*70,v=r()<.5?0:255;c.strokeStyle=`rgba(${v},${v},${v},${.025+r()*.06})`;c.lineWidth=3+r()*16;c.beginPath();c.moveTo(x,y);c.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);c.stroke()}},{raw:1})}
const A=cv(),B=cv();
function clr(c){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.clearRect(0,0,W,H)}
// draw a character through the paint/lighting pipeline
function actor(m,t,draw,o={}){clr(A);A.save();draw(A);A.restore();
  if(o.shade){A.globalCompositeOperation='source-atop';A.fillStyle=o.shade(A);A.fillRect(0,0,W,H);A.globalCompositeOperation='source-over'}
  m.save();m.globalAlpha=o.alpha??1;if(o.blur)m.filter=`blur(${o.blur}px)`;m.drawImage(A.canvas,0,0);m.filter='none';
  clr(B);const k=Math.floor(t*8);B.drawImage(texture(),-(k*137%200),-(k*71%200),W+200,H+200);B.globalCompositeOperation='destination-in';B.drawImage(A.canvas,0,0);
  m.globalCompositeOperation='overlay';m.globalAlpha=(o.alpha??1)*(o.tex??.3);m.drawImage(B.canvas,0,0);
  if(o.rim){const [col,dx,dy,al,bl]=o.rim;clr(B);B.drawImage(A.canvas,0,0);B.globalCompositeOperation='source-in';B.fillStyle=col;B.fillRect(0,0,W,H);B.globalCompositeOperation='destination-out';B.filter=`blur(${bl||5}px)`;B.drawImage(A.canvas,dx,dy);B.drawImage(A.canvas,dx,dy);B.filter='none';m.globalCompositeOperation='screen';m.globalAlpha=(o.alpha??1)*al;m.drawImage(B.canvas,0,0)}
  m.restore()}
// ---------- rain ----------
function rain(m,t,o={}){const n=o.n||170,r=rng(o.seed||5),sp=o.speed||1500,sl=o.slant??.13;m.save();m.globalCompositeOperation='screen';
  for(let i=0;i<n;i++){const z=r(),x0=r()*1400-160,p=r(),L=(40+z*110)*(o.len||1),y=((p*2200+t*sp*(.6+z*.7))%2200)-140,x=x0-y*sl;m.strokeStyle=rgba(o.col||'#bcd3e6',(.08+z*.22)*(o.a??1));m.lineWidth=1+z*2.4;m.beginPath();m.moveTo(x,y);m.lineTo(x-L*sl,y+L);m.stroke()}
  m.restore()}
function splashes(m,t,y0,y1,n=40,a=1){const r=rng(31);m.save();for(let i=0;i<n;i++){const ph=(t*1.7+r())%1,k=Math.floor(t*1.7+i*.37),q=rng(i*91+k),x=q()*W,y=lerp(y0,y1,q()),s=(y-y0)/(y1-y0)*.8+.4;m.strokeStyle=`rgba(200,222,240,${(1-ph)*.35*a})`;m.lineWidth=2*s;m.beginPath();m.ellipse(x,y,ph*34*s,ph*9*s,0,0,TAU);m.stroke()}m.restore()}
// ---------- umbrella ----------
// o=openness; canopy seen from outside
function umbrella(c,x,y,s,o,rot=0,opt={}){c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);
  const col=opt.col||'#c22a2c',w=lerp(26,300,o),h=lerp(300,165,o),sag=lerp(6,36,o),N=6,dk=mix(col,'#2a0610',.55),lt=mix(col,'#ff9a72',.45);
  const sh=opt.shaft??430;
  S(c,[[0,0],[0,sh]],'#2b2326',9);S(c,[[0,sh],[0,sh+52,30,sh+60,40,sh+22]],'#6a3a22',15);S(c,[[-2,sh],[-2,sh+48,28,sh+54,36,sh+22]],'#a8673c',4);
  if(o>.35){ // underside
    P(c,[[-w,h],[-w*.6,h-sag*1.6,w*.6,h-sag*1.6,w,h],[w*.5,h+sag*.9,-w*.5,h+sag*.9,-w,h]],dk)}
  const e=[];for(let i=0;i<=N;i++){const a=-Math.PI/2+Math.PI*i/N;e.push([Math.sin(a)*w,h+(1-Math.abs(Math.sin(a)))*sag*.9])}
  for(let i=0;i<N;i++){const a=e[i],b=e[i+1],k=i/(N-1),u=(a[0])/w,v=b[0]/w,sh1=mix(mix(lt,col,cl(k*2.2)),dk,cl(k*1.5-.62));
    P(c,[[0,-14],[u*w*.62,lerp(-6,-14,o),u*w*.98,h*.42,a[0],a[1]],[(a[0]+b[0])/2,(a[1]+b[1])/2-sag*.75,b[0],b[1]],[v*w*.98,h*.42,v*w*.62,lerp(-6,-14,o),0,-14]],sh1);
    if(o>.3)S(c,[[0,-14],[u*w*.62,-14,u*w*.98,h*.42,a[0],a[1]]],rgba(dk,.55),2.4)}
  if(o<.5){c.globalAlpha=1-o*2;S(c,[[-w*.7,h*.62],[0,h*.66,w*.7,h*.6]],mix(col,'#2a0610',.7),9);for(let i=-1;i<=1;i++)S(c,[[i*w*.3,20],[i*w*.6,h*.5,i*w*.5,h-6]],rgba(dk,.7),3);c.globalAlpha=1}
  S(c,[[0,-14],[0,-40]],'#2b2326',7);
  if(opt.hl!==0){c.globalAlpha=.35*o;S(c,[[-w*.62,h*.42],[-w*.5,h*.1,-w*.22,-2]],'#ffd9c4',12);c.globalAlpha=1}
  c.restore()}
// underside of canopy, filling the space behind/above a head
function canopyIn(c,x,y,s,col='#a92327'){c.save();c.translate(x,y);c.scale(s,s);const N=8,R=620,dk=mix(col,'#22050d',.62);
  P(c,[[-R,120],[-R*.92,-230,-R*.45,-430,0,-440],[R*.45,-430,R*.92,-230,R,120],[R*.5,20,-R*.5,20,-R,120]],col);
  for(let i=0;i<N;i++){const a=Math.PI+Math.PI*i/N,b=Math.PI+Math.PI*(i+1)/N,m=(i%2);const X=q=>Math.cos(q)*R,Y=q=>120+Math.sin(q)*560;
    P(c,[[0,-60],[X(a),Y(a)],[(X(a)+X(b))/2*.96,(Y(a)+Y(b))/2+18,X(b),Y(b)]],rgba(m?dk:mix(col,'#ff7d56',.35),m?.55:.34));S(c,[[0,-60],[X(a)*.5,Y(a)*.55-40,X(a),Y(a)]],'rgba(30,8,14,.75)',6)}
  c.fillStyle=lg(c,0,-440,0,140,[0,'rgba(255,150,110,.25)'],[.5,'rgba(60,5,20,.1)'],[1,'rgba(30,2,14,.6)']);P(c,[[-R,120],[-R*.92,-230,-R*.45,-430,0,-440],[R*.45,-430,R*.92,-230,R,120],[R*.5,20,-R*.5,20,-R,120]]);c.fill();c.restore()}
// ---------- the face ----------
const ADULT={skin:'#a8693f',lt:'#d79a68',dk:'#6b3b2a',hair:'#1b1216',hairL:'#4b3036',lip:'#8f4038',cloth:'#51687e',cloth2:'#3a4c60',age:1,style:'braid'};
const GIRL={skin:'#b07146',lt:'#e0a673',dk:'#73412c',hair:'#1a1115',hairL:'#4d3036',lip:'#a5544a',cloth:'#e9e6dd',cloth2:'#25355c',age:0,style:'plaits'};
const FRIEND={skin:'#b87d52',lt:'#e6b181',dk:'#7d4a33',hair:'#241619',hairL:'#6a433c',lip:'#b04a4c',cloth:'#d9a13b',cloth2:'#a96b1f',age:1,style:'bob'};
function head(c,K,st,x,y,s){const q=Object.assign({yaw:0,pitch:0,tilt:0,blink:0,gx:0,gy:0,sad:0,brow:0,smile:0,open:0,trem:0,press:0,tear:0,well:0,blush:0,breath:0,lipc:K.lip,wet:0,hairBlow:0},st);
  if(K!==HZ.skip){x=540+(x-540)*HZ.k+HZ.dx;y=720+(y-720)*HZ.k+HZ.dy;s*=HZ.k}const child=!K.age,ew=child?1.24:1.04,Y=q.yaw;c.save();c.translate(x,y);c.scale(s,s);
  // --- body
  c.save();c.translate(0,q.breath*5);
  const hb=(q.hairBlow||0)*10;
  // back hair
  if(K.style=='bun'){P(c,[[-158,-50],[-182,-240,-60,-284,0,-282],[66,-284,186,-235,160,-50],[166,40,140,90,100,120],[-100,120],[-150,90,-166,40,-158,-50]],K.hair);c.fillStyle=lg(c,-190,60,-60,190,[0,K.hairL],[1,K.hair]);c.beginPath();c.ellipse(-128,136,62,56,.3,0,TAU);c.fill();for(let i=0;i<5;i++)S(c,[[-176+i*12,110+i*8],[-140+i*8,90+i*16,-90+i*4,120+i*14]],rgba('#55504f',.5),3);if(K.gajra){const r2=rng(8);for(let i=0;i<34;i++){const a=i/34*TAU*1.0+r2()*.1,fx=-128+Math.cos(a)*(66+r2()*9),fy=134+Math.sin(a)*(62+r2()*9);for(let k=0;k<5;k++){c.fillStyle=k%2?'#fffef6':'#e6dfc9';c.beginPath();c.ellipse(fx+Math.cos(k*1.256+i)*8,fy+Math.sin(k*1.256+i)*8,8.5,5,k*1.256+i,0,TAU);c.fill()}c.fillStyle='#e9cf7a';c.beginPath();c.arc(fx,fy,3,0,TAU);c.fill()}}}
  else if(K.style=='bob')P(c,[[-168,-60],[-190,-250,-60,-292,0,-290],[70,-292,196,-245,176,-50],[190,80,186,190,150,262+hb],[60,230,-60,230,-140,266+hb],[-186,190,-186,60,-168,-60]],K.hair);
  else P(c,[[-160,-60],[-182,-240,-60,-284,0,-282],[66,-284,186,-235,162,-50],[176,60,150,150,110,200],[40,240,-60,240,-112,200],[-160,140,-172,40,-160,-60]],K.hair);
  // neck + shoulders
  const sh=child?205:255;
  P(c,[[-58,150],[-54,235,-62,262,-90,282],[0,330],[90,282],[62,262,54,235,58,150]],lg(c,0,150,0,320,[0,mix(K.skin,K.dk,.75)],[.5,mix(K.skin,K.dk,.35)],[1,K.skin]));
  P(c,[[-84,272],[-150,300,-sh+20,316,-sh,392],[-sh-30,520,-sh-36,700,-sh-34,1300],[sh+34,1300],[sh+36,700,sh+30,520,sh,392],[sh-20,316,150,300,84,272],[50,330,-50,330,-84,272]],lg(c,-sh,300,sh,760,[0,mix(K.cloth,'#ffffff',.12)],[.5,K.cloth],[1,mix(K.cloth,'#0b0d18',.35)]));
  if(child&&K.home){P(c,[[-96,276],[-70,372,70,372,96,276],[126,290],[96,430,-96,430,-126,290]],K.cloth2);for(let i=0;i<9;i++){c.fillStyle=K.cloth2;c.beginPath();c.arc(-108+i*27,352+34*Math.sin(i/8*Math.PI),15,0,TAU);c.fill()}for(const f of [-1,1]){c.filter='blur(10px)';S(c,[[f*120,400],[f*90,560,f*110,900]],rgba('#7a3a10',.28),22);c.filter='none'}}
  else if(child){ // uniform: collar + pinafore
    P(c,[[-112,300],[-120,470],[-140,900],[140,900],[120,470],[112,300],[80,296],[70,440,-70,440,-80,296]],lg(c,0,300,0,900,[0,K.cloth2],[1,mix(K.cloth2,'#05070f',.4)]));
    P(c,[[-86,268],[-122,300],[-66,384],[-6,322]],'#f3f0e6');P(c,[[86,268],[122,300],[66,384],[6,322]],'#dcd8cd');
    S(c,[[-66,384],[-6,322]],'rgba(60,60,80,.4)',3);S(c,[[66,384],[6,322]],'rgba(60,60,80,.4)',3)
  }else{ // kurta neckline + folds
    P(c,[[-84,272],[-60,350,-20,392,0,440],[20,392,60,350,84,272],[96,280],[74,370,26,410,0,474],[-26,410,-74,370,-96,280]],K.cloth2);
    P(c,[[-80,276],[-56,350,-18,390,0,432],[18,390,56,350,80,276],[40,322,-40,322,-80,276]],lg(c,0,280,0,430,[0,mix(K.skin,K.dk,.3)],[1,K.skin]));
    for(const f of [-1,1]){c.filter='blur(12px)';S(c,[[f*205,380],[f*160,480,f*182,640,f*160,860]],rgba('#0b0d18',.3),20);S(c,[[f*120,350],[f*80,480,f*96,640,f*70,860]],rgba('#0b0d18',.16),16);S(c,[[f*150,360],[f*130,520,f*130,640,f*110,860]],rgba('#ffffff',.1),16);c.filter='none'}
    if(K.old||K.drape){P(c,[[84,270],[150,298,sh-20,314,sh,392],[sh+36,700,sh+34,1300],[-sh-34,1300],[-sh-34,660],[-120,560,30,430,84,270]],lg(c,-200,300,240,800,[0,'#fbf3df'],[.6,K.sari],[1,mix(K.sari,'#3a2c20',.35)]));P(c,[[84,270],[98,276],[46,440,-100,580,-sh-34,690],[-sh-34,650],[-120,556,28,428,84,270]],'#c1912f');for(const q of [0,1,2,3])S(c,[[120+q*30,310+q*14],[90+q*34,520,-30+q*60,880]],rgba('#6b5236',.2),9)}
    S(c,[[-30,318],[-60,300,-84,290]],rgba(K.dk,.35),4);S(c,[[30,318],[60,300,84,290]],rgba(K.dk,.35),4)}
  c.restore();
  // --- head group
  c.save();c.translate(0,150);c.rotate(q.tilt);c.translate(Y*8,-150+q.pitch*10);
  // ears
  for(const f of [-1,1]){const ex=f*150-Y*16;c.save();c.translate(ex,8);c.scale(f*(1-f*Y*.45),1);P(c,[[-8,-34],[24,-46,30,-6,16,20],[10,42,-6,44,-10,26]],mix(K.skin,K.dk,.25));S(c,[[4,-24],[18,-22,14,4,4,18]],rgba(K.dk,.5),4);c.fillStyle='#e6b54a';c.beginPath();c.arc(6,44,child?5:7,0,TAU);c.fill();c.restore()}
  const j=Y*20,fw=child?152:148;
  const face=[[-fw,-60],[-fw-2,-190,-74,-238,0,-238],[74,-238,fw+2,-190,fw,-60],[fw+3+j*.2,30,140+j*.5,child?88:86,108+j*.7,child?128:134],[82+j,child?172:176,44+j,child?200:214,j,child?202:217],[-44+j,child?200:214,-82+j,child?172:176,-108+j*.7,child?128:134],[-136+j*.5,child?92:86,-fw-3+j*.2,30,-fw,-60]];
  P(c,face,K.skin);c.save();P(c,face);c.clip();
  // form shading, soft
  c.filter='blur(26px)';
  P(c,[[-180,-140],[-60,-180,-20,-60,-30+j,40],[-20,120,-60,170,-60,190],[-200,120]],rgba(K.lt,.85));
  P(c,[[190,-240],[190,240],[20,250],[70,190,104+j,130,112+j,60],[104,-40,150,-120,130,-230]],rgba(K.dk,.78));
  c.filter='blur(16px)';
  c.fillStyle=rgba(K.dk,.55);c.beginPath();c.ellipse(j,226,92,24,0,0,TAU);c.fill();
  c.fillRect(-160,-240,320,34);
  for(const f of [-1,1]){c.fillStyle=rgba('#d4553f',.2+q.blush*.4);c.beginPath();c.ellipse(f*86+Y*30,72,42,28,0,0,TAU);c.fill();c.fillStyle=rgba(K.dk,.42);c.beginPath();c.ellipse(f*62+Y*36,-20,46,20,0,0,TAU);c.fill()}
  c.fillStyle=rgba(K.lt,.6);c.beginPath();c.ellipse(-16+Y*22,-130,60,34,0,0,TAU);c.fill();
  c.filter='none';c.restore();
  const X=Y*36; // feature parallax
  // --- nose
  c.save();c.filter='blur(5px)';P(c,[[8+X*1.1,-22],[24+X*1.25,30,30+X*1.4,64,32+X*1.4,82],[14+X*1.4,96,4+X*1.4,90,4+X*1.4,70],[10+X*1.2,30,2+X,0,8+X*1.1,-22]],rgba(K.dk,.5));
  c.fillStyle=rgba(K.dk,.45);c.beginPath();c.ellipse(X*1.4,100,26,7,0,0,TAU);c.fill();c.fillStyle=rgba('#fff0dc',.42);c.beginPath();c.ellipse(-4+X*1.45,66,9,13,0,0,TAU);c.fill();c.beginPath();c.ellipse(-5+X*1.15,16,5,30,0,0,TAU);c.fill();c.restore();
  const nx=X*1.4;S(c,[[-25+nx,74],[-34+nx,88,-22+nx,96,-15+nx,90]],rgba(K.dk,.8),4);S(c,[[25+nx,74],[34+nx,88,22+nx,96,15+nx,90]],rgba(K.dk,.95),4.5);
  P(c,[[-17+nx,89],[-10+nx,83,-5+nx,92],[-10+nx,95,-17+nx,89]],rgba('#3a1712',.75));P(c,[[17+nx,89],[10+nx,83,5+nx,92],[10+nx,95,17+nx,89]],rgba('#3a1712',.8));
  // --- eyes
  for(const f of [-1,1]){const k=1-f*Y*.16*(1);c.save();c.translate(f*(child?66:64)+X,child?6:-4);c.scale(f*k*ew,ew);
    const smE=Math.max(0,q.smile)*5,o=(1-q.blink)*(1-.12*Math.max(0,q.smile)),up=-(24*o)+2*q.blink*4+(q.sad*2),lo=13-smE-q.blink*2;
    const upper=[[-38,7],[-24,up-2,8,up-8,42,-3]],eye=[...upper,[26,lo+3,-16,lo+7,-38,7]];
    P(c,eye,'#efe3d6');c.save();P(c,eye);c.clip();
    const ix=2+f*q.gx*14,iy=-4+q.gy*11,R=child?21:19.5;
    c.fillStyle=rg(c,ix,iy,R,[0,'#1a0c08'],[.42,'#26120b'],[.55,'#4e2a17'],[.88,'#6d3d20'],[1,'#1f0f0a']);c.beginPath();c.arc(ix,iy,R,0,TAU);c.fill();
    c.fillStyle='rgba(160,96,48,.5)';c.beginPath();c.ellipse(ix,iy+10,11,6,0,0,TAU);c.fill();
    c.filter='blur(4px)';P(c,[[-44,up-22],[46,up-22],[46,up+8],[0,up+4,-44,up+16]],'rgba(40,14,16,.6)');c.filter='none';
    c.fillStyle='rgba(255,252,245,.95)';c.beginPath();c.arc(ix-f*7,iy-8,5.4,0,TAU);c.fill();c.beginPath();c.arc(ix+f*8,iy+7,2.6,0,TAU);c.fill();
    c.fillStyle='rgba(200,110,96,.7)';c.beginPath();c.arc(-36,6,5,0,TAU);c.fill();
    if(q.well>0){c.fillStyle=`rgba(215,236,250,${.75*q.well})`;c.beginPath();c.ellipse(0,lo+4,36,3+5*q.well,0,0,TAU);c.fill();c.fillStyle=`rgba(255,255,255,${.9*q.well})`;c.beginPath();c.ellipse(10,lo+1,7,2.4,0,0,TAU);c.fill()}
    c.restore();
    // lash line: tapered
    P(c,[[-39,8],[-24,up-5,8,up-13,45,-6],[52,-11],[48,0],[36,0],[8,up-4,-24,up+1,-39,8]],'#1c0d0e');
    if(o>.25)S(c,[[-32,up*.2-8],[-14,up-16,14,up-19,42,-15]],rgba(K.dk,.75),3.4);
    S(c,[[-28,lo+3],[-8,lo+7,18,lo+5,38,2]],rgba(K.dk,.38),2.2);
    if(K.age){S(c,[[-34,lo+14],[-10,lo+24,16,lo+22,30,lo+13]],rgba(K.dk,.06+.14*q.sad),4)}
    c.restore();
    // brow
    c.save();c.translate(f*64+X*1.05,-56-q.brow*13+(q.smile>0?-3*q.smile:0));c.scale(f*k,1);const si=q.sad*16;
    P(c,[[-42,8-si],[-20,-9-si*.5,16,-15+si*.25,52,3+si*.35],[16,-4+si*.25,-14,3-si*.5,-41,18-si]],K.brow||'#21120f');c.restore()}
  // mole
  c.fillStyle='#3a1a14';if(K!==FRIEND){c.beginPath();c.arc(-46+X*1.1,36,4.2,0,TAU);c.fill()}
  // --- mouth
  {const mx=X*1.3,my=134+(child?-4:0),w=(child?37:42)+Math.max(0,q.smile)*(child?25:25)-q.press*4,cy=-q.smile*(child?21:22)+q.sad*3,tr=q.trem*2.2,op=q.open*30,up=9*(1-q.press*.55),dn=17*(1-q.press*.5);
   c.save();c.translate(mx,my);
   c.filter='blur(6px)';c.fillStyle=rgba(K.dk,.4);c.beginPath();c.ellipse(0,dn+op+13,30,6,0,0,TAU);c.fill();c.filter='none';
   if(q.smile>.3&&K.age){S(c,[[-w-8,cy-14],[-w-20,cy,-w-14,cy+14]],rgba(K.dk,.16*q.smile),5);S(c,[[w+8,cy-14],[w+20,cy,w+14,cy+14]],rgba(K.dk,.18*q.smile),5)}
   if(op>.6){P(c,[[-w,cy],[-w*.4,-2+tr,w*.4,-2-tr,w,cy],[w*.55,op*1.25+4,-w*.55,op*1.25+4,-w,cy]],'#3b1014');
     c.save();P(c,[[-w,cy],[-w*.4,-2,w*.4,-2,w,cy],[w*.55,op*1.25+4,-w*.55,op*1.25+4,-w,cy]]);c.clip();if(q.open>.2){P(c,[[-w*.86,cy-5],[w*.86,cy-5],[w*.7,cy*.2+op*.36+4,-w*.7,cy*.2+op*.36+4,-w*.86,cy-5]],'#f4ece0');c.fillStyle='#b04f4c';c.beginPath();c.ellipse(0,op*1.12+4,w*.5,op*.34,0,0,TAU);c.fill()}c.restore()}
   P(c,[[-w,cy],[-w*.5,-up*.9+cy*.3+tr,-13,-up-2,-6,-up+cy*.1],[0,-up+3],[6,-up+cy*.1],[13,-up-2,w*.5,-up*.9+cy*.3-tr,w,cy],[w*.4,1+tr*.5,-w*.4,1-tr*.5,-w,cy]],mix(q.lipc,'#2a0c10',.18));
   P(c,[[-w,cy],[-w*.4,op+1-tr*.5,w*.4,op+1+tr*.5,w,cy],[w*.55,op+dn+4+tr,-w*.55,op+dn+4-tr,-w,cy]],q.lipc);
   c.filter='blur(2.5px)';c.fillStyle='rgba(255,220,205,.38)';c.beginPath();c.ellipse(-7,op+dn*.62,14,3.6,0,0,TAU);c.fill();c.filter='none';
   if(op<=.6)S(c,[[-w,cy],[-w*.4,1-tr,w*.4,1+tr,w,cy]],'rgba(50,14,16,.8)',2.8);c.restore()}
  if(K.old){const w=(p,a,l)=>S(c,p,rgba(K.dk,a),l);c.save();c.filter='blur(1.2px)';
    for(const f of [-1,1]){const k=1-f*Y*.2;w([[f*36+X*1.2,88],[f*(70*k)+X,106,f*(66*k)+X,148]],.5,4.5);w([[f*112*k+X,-6],[f*126*k+X,-14,f*138*k+X,-22]],.45,3);w([[f*112*k+X,6],[f*128*k+X,8,f*140*k+X,4]],.42,3);w([[f*108*k+X,18],[f*122*k+X,28,f*132*k+X,32]],.36,3);w([[f*94*k+X,30],[f*66+X,46,f*36+X,34]],.34,3.5);w([[f*88*k+X,110],[f*100*k+X,134,f*92*k+X,158]],.28,4)}
    w([[-70+X,-112],[-30+X,-120,0+X,-113],[36+X,-121,72+X,-111]],.3,3.4);w([[-58+X,-92],[-20+X,-99,10+X,-93],[34+X,-98,60+X,-91]],.24,3);w([[-7+X,-60],[-9+X,-46,-5+X,-36]],.3,3);w([[8+X,-60],[10+X,-46,6+X,-36]],.3,3);w([[-20+X,176],[0+X,182,22+X,176]],.3,3.5);c.restore();
    c.save();c.strokeStyle='#8d6a34';c.lineWidth=5;for(const f of [-1,1]){c.beginPath();c.ellipse(f*66+X,2,52*(1-f*Y*.14),47,0,0,TAU);c.stroke();c.fillStyle='rgba(225,238,246,.07)';c.fill();S(c,[[f*(118*(1-f*Y*.14))+X,-6],[f*148,-14]],'#8d6a34',5);S(c,[[f*66+X-26,-26],[f*66+X-8,-36]],'rgba(255,255,255,.35)',4)}S(c,[[-15+X,-4],[X,-14,15+X,-4]],'#8d6a34',5);c.restore()}
  // --- tear
  if(q.tear>0){const f=-1,tx=f*52+X,ty0=14,len=q.tear*150;c.save();c.strokeStyle='rgba(222,240,252,.55)';c.lineWidth=5;c.beginPath();c.moveTo(tx,ty0);c.quadraticCurveTo(tx-16,ty0+len*.5,tx-12+len*.05,ty0+len);c.stroke();c.fillStyle='rgba(240,250,255,.92)';c.beginPath();c.ellipse(tx-12+len*.05,ty0+len,6.5,9.5,0,0,TAU);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(tx-14+len*.05,ty0+len-3,2.3,0,TAU);c.fill();c.restore()}
  // --- hair front
  const hg=lg(c,-160,-280,170,0,[0,K.hairL],[.35,mix(K.hair,K.hairL,.45)],[.7,K.hair],[1,'#0c070a']);
  const px=-14+Y*30;
  if(K.style=='bob'){
    P(c,[[px-34,-262],[40,-300,196,-262,178,-40],[190,70,184,150,152,214],[126,160,146,60,142,0],[140,-90,96,-150,px,-206]],hg);
    P(c,[[px-20,-262],[-120,-300,-196,-230,-176,-40],[-190,70,-184,150,-150,220],[-126,160,-150,60,-146,0],[-140,-80,-100,-150,px,-206]],hg)}
  else{
    P(c,[[px,-250],[70,-300,190,-250,168,-20],[162,20],[154,-56,136,-104,100,-134],[60,-164,22,-176,px,-186]],hg);
    P(c,[[px,-250],[-90,-300,-190,-240,-168,-20],[-162,20],[-156,-56,-136,-104,-100,-134],[-70,-162,-34,-176,px,-186]],hg)}
  // strands
  const r=rng(12);for(let i=0;i<26;i++){const f=i%2?1:-1,u=r();S(c,[[px+f*4,-248+u*34],[f*(60+u*30),-262+u*66,f*(140+u*14),-190+u*70,f*(158+u*8),-70+u*70]],rgba(i%3?K.hairL:(K.str||'#a06a55'),.16+r()*.2),1.6+r()*2.4)}
  c.filter='blur(7px)';S(c,[[px-26,-240],[-96,-236,-142,-190,-152,-100]],rgba('#c08a78',.26),22);S(c,[[px+30,-240],[96,-240,146,-190,156,-110]],rgba('#8a6a78',.18),18);c.filter='none';for(let i=0;i<9;i++){const u=i/9,f=i%2?1:-1;S(c,[[f*(20+u*90),-272+u*u*40],[f*(50+u*110),-296+u*70+osc(u,2)*6,f*(90+u*90)+hb,-262+u*110]],rgba(K.hair,.65),1.8)}
  S(c,[[px,-248],[px+2,-212,px,-187]],mix(K.skin,K.dk,.4),4);
  if(K.style!='bob')for(let i=0;i<5;i++){const u=i/5,sw=hb+osc(u,1)*4;S(c,[[-140+u*22,-90-u*40],[-168+u*10+sw,-20,-158+u*12+sw*1.5,60+u*30,-150+u*8+sw*2,110+u*30]],rgba(K.hair,.9),2.2)}
  if(K.bindi){c.fillStyle=K.bindi;c.beginPath();c.arc(X*1.05,-84,K.jewel?12:7.5,0,TAU);c.fill()}
  if(K.jewel){const gd='#e8b64c',dg='#9a6a1c';for(const f of [-1,1]){S(c,[[f*(112)+X,-10],[f*128+X,-16,f*136+X,-24]],'#160a0c',5)}
    S(c,[[px,-250],[px+4,-200,X*1.0,-134]],gd,7);c.fillStyle=gd;c.beginPath();c.arc(X,-122,17,0,TAU);c.fill();c.fillStyle='#b3262b';c.beginPath();c.arc(X,-122,8,0,TAU);c.fill();c.fillStyle='#fff3da';c.beginPath();c.arc(X,-101,5,0,TAU);c.fill();
    for(const f of [-1,1]){for(let i=0;i<9;i++){const u=i/8;c.fillStyle=i%2?gd:'#f6d98a';c.beginPath();c.arc(px+f*(14+u*128),-214+u*u*104,7,0,TAU);c.fill()}
      const ex=f*152-Y*16;c.fillStyle=gd;c.beginPath();c.arc(ex,54,15,0,TAU);c.fill();c.fillStyle='#b3262b';c.beginPath();c.arc(ex,54,6,0,TAU);c.fill();P(c,[[ex-19,92],[ex-17,66,ex+17,66,ex+19,92]],dg);P(c,[[ex-16,90],[ex-14,68,ex+14,68,ex+14,90]],gd);for(let i=0;i<4;i++){c.fillStyle='#fff0cf';c.beginPath();c.arc(ex-14+i*9.4,97,4,0,TAU);c.fill()}}}
  if(K.flower){const r2=rng(5);for(let i=0;i<16;i++){const a=r2()*TAU,d=r2()*34,fx=142-Y*10+Math.cos(a)*d*.8,fy=-52+Math.sin(a)*d;for(let k=0;k<5;k++){c.fillStyle=k%2?'#fffdf4':'#ebe4cf';c.beginPath();c.ellipse(fx+Math.cos(k*1.256)*6,fy+Math.sin(k*1.256)*6,6.5,4,k*1.256,0,TAU);c.fill()}c.fillStyle='#e9cf7a';c.beginPath();c.arc(fx,fy,2.6,0,TAU);c.fill()}}
  c.restore();
  if(K.jewel){for(let j=0;j<2;j++){const n=17+j*6,wd=86+j*40,dp=52+j*74;for(let i=0;i<n;i++){const u=i/(n-1)*2-1,bx=u*wd,by=270+j*18+(1-u*u)*dp;c.fillStyle='#8c5f18';c.beginPath();c.arc(bx+1,by+3,j?9:7,0,TAU);c.fill();c.fillStyle=i%3==1?'#f9e2a0':'#e0ab3f';c.beginPath();c.arc(bx,by,j?8:6.5,0,TAU);c.fill()}}c.fillStyle='#e0ab3f';c.beginPath();c.arc(0,372,19,0,TAU);c.fill();c.fillStyle='#b3262b';c.beginPath();c.arc(0,372,9,0,TAU);c.fill()}
  // braids
  const braid=(bx,by,n,sz,dir)=>{for(let i=0;i<n;i++){const u=i/n,yy=by+i*sz*.86,xx=bx+Math.sin(u*2+dir)*10+hb*u;c.save();c.translate(xx,yy);c.rotate((i%2?-1:1)*.42);c.fillStyle=lg(c,-sz,0,sz,0,[0,K.hairL],[.5,K.hair],[1,'#0c070a']);c.beginPath();c.ellipse(0,0,sz*(.72-u*.2),sz*.62,0,0,TAU);c.fill();S(c,[[-sz*.4,-sz*.2],[0,-sz*.4,sz*.4,-sz*.1]],rgba(K.hairL,.7),2);c.restore()}return[bx+Math.sin(2+dir)*10+hb,by+n*sz*.86]};
  if(K.style=='braid'){const e=braid(-128,190,11,40,1);c.fillStyle='#8a2f33';c.beginPath();c.ellipse(e[0],e[1],17,10,0,0,TAU);c.fill();P(c,[[e[0]-12,e[1]+6],[e[0]-20,e[1]+60,e[0],e[1]+78],[e[0]+18,e[1]+50,e[0]+12,e[1]+6]],K.hair)}
  if(K.style=='plaits')for(const f of [-1,1]){const e=braid(f*150,130,8,34,f);c.fillStyle='#f0ece2';for(const g of [-1,1]){c.beginPath();c.ellipse(e[0]+g*20,e[1],22,11,g*.5,0,TAU);c.fill()}c.fillStyle='#cfcabd';c.beginPath();c.arc(e[0],e[1],8,0,TAU);c.fill();P(c,[[e[0]-9,e[1]+6],[e[0]-14,e[1]+34,e[0],e[1]+48],[e[0]+14,e[1]+30,e[0]+9,e[1]+6]],K.hair)}
  c.restore()}
const DAU={skin:'#a8693f',lt:'#d79a68',dk:'#6b3b2a',hair:'#1b1216',hairL:'#4b3036',lip:'#9a4038',cloth:'#b0503a',cloth2:'#6f2c25',age:1,style:'braid'};
const AMMA={skin:'#a06a45',lt:'#d2a077',dk:'#63392a',hair:'#8f8a88',hairL:'#d2cdc8',lip:'#8c584b',cloth:'#7e5a3a',cloth2:'#5c3f28',sari:'#eadfc4',age:1,old:1,style:'bun',brow:'#6d6462',str:'#f1ece6'};
const blink=(t,off=0,per=3.4)=>{const x=((t+off)%per);return x<.22?Math.sin(x/.22*Math.PI):0};
// ---------- full figures (feet at 0,0) ----------
const DF={skin:'#9b6240',top:'#b0503a',bot:'#d8d2c4',hair:'#1b1216',h:780,kind:'adult'};
const GF={skin:'#9b6240',top:'#e6e3da',bot:'#26365e',hair:'#1a1115',h:560,kind:'girl'},BF={skin:'#935c3b',top:'#e6e3da',bot:'#3a4157',hair:'#1a1115',h:580,kind:'boy'},AF={skin:'#9b6240',top:'#566f87',bot:'#d8d2c4',hair:'#1b1216',h:780,kind:'adult'};
function limb(c,x,y,a1,l1,a2,l2,w,col,col2,foot){const kx=x+Math.sin(a1)*l1,ky=y+Math.cos(a1)*l1,fx=kx+Math.sin(a2)*l2,fy=ky+Math.cos(a2)*l2;S(c,[[x,y],[kx,ky]],col,w);S(c,[[kx,ky],[fx,fy]],col2,w*.74);if(foot){c.save();c.translate(fx,fy);c.rotate(-a2*.6);P(c,[[-w*.4,-6],[w*.3,-8,w*1.25,4,w*1.3,12],[-w*.45,12]],foot);c.restore()}return[fx,fy]}
function walker(c,K,x,y,s,ph,o={}){ // side view, facing right (o.flip for left)
  c.save();c.translate(x,y);c.scale(o.flip?-s:s,s);const h=K.h,am=o.stand?0:o.run?1.75:1,bob=Math.abs(Math.sin(ph*TAU))*7*am,L=h*.235;c.translate(0,-bob);
  const hip=-h*.47;for(const [f,d] of [[.5,.62],[0,1]]){const p=(ph+f)*TAU,a=Math.sin(p)*.46*am+(o.stand?(f?-.05:.05):0),k=a-(Math.max(0,Math.cos(p))*.75*am);const cl1=K.kind=='girl'?K.skin:K.bot;limb(c,0,hip,a,L,k,L,K.kind=='adult'?34:26,mix(cl1,'#0a0a14',1-d),mix(cl1,'#0a0a14',1-d),K.kind=='adult'?'#4a3026':'#17151b')}
  const p=ph*TAU,arm=Math.sin(p)*.4*am;
  if(K.kind!='adult'){c.fillStyle='#6b4a2c';P(c,[[-52,-h*.76],[-82,-h*.7,-80,-h*.5,-46,-h*.47],[-20,-h*.5],[-20,-h*.76]],'#5a4a3a')}
  if(K.kind=='girl'){const sw=Math.sin(p)*10;P(c,[[-28,-h*.55],[-62+sw,-h*.26],[0,-h*.235,58+sw,-h*.26],[30,-h*.55]],lg(c,-60,0,60,0,[0,mix(K.bot,'#8aa4d8',.25)],[1,mix(K.bot,'#05070f',.4)]))}
  if(K.kind=='adult'){const sw=Math.sin(p)*9;P(c,[[-34,-h*.55],[-56+sw,-h*.25],[0,-h*.225,52+sw,-h*.25],[34,-h*.55]],mix(K.top,'#10141f',.15))}
  P(c,[[-30,-h*.78],[-46,-h*.68,-36,-h*.56,-30,-h*.5],[34,-h*.5],[40,-h*.6,42,-h*.72,24,-h*.79]],lg(c,-40,0,44,0,[0,mix(K.top,'#ffffff',.15)],[1,mix(K.top,'#101424',.4)]));
  if(K.kind=='girl')P(c,[[-24,-h*.76],[-30,-h*.5],[32,-h*.5],[22,-h*.76],[12,-h*.68,-12,-h*.68,-24,-h*.76]],K.bot);
  P(c,[[-12,-h*.84],[-14,-h*.76],[14,-h*.76],[13,-h*.84]],mix(K.skin,'#2a120c',.4));
  // head profile
  c.save();c.translate(4,-h*.9);c.rotate(o.nod||0);const R=h*.078;P(c,[[-R*.9,-R*.4],[-R*.7,-R*1.3,R*.7,-R*1.35,R*.92,-R*.35],[R*.98,-R*.1],[R*1.2,R*.2],[R*.96,R*.32],[R*1.02,R*.6],[R*.84,R*1.05,R*.4,R*1.15,R*.1,R*1.02],[-R*.5,R*.8,-R*.9,R*.3,-R*.9,-R*.4]],K.skin);
  P(c,[[R*.86,-R*.5],[R*.6,-R*1.5,-R*1.1,-R*1.6,-R*1.2,-R*.1],[-R*1.2,R*.5,-R*.8,R*.8,-R*.4,R*.7],[-R*.2,R*.1,-R*.1,-R*.3,R*.86,-R*.5]],K.hair);
  P(c,[[R*.55,-R*.02],[R*.72,-R*.14,R*.86,0],[R*.7,R*.06,R*.55,-R*.02]],'#1a0b0b');S(c,[[R*.5,-R*.26],[R*.7,-R*.36,R*.88,-R*.24]],'#1a0b0b',3);
  S(c,[[R*.7,R*.56],[R*.84,R*.58+(o.smile?-3:3),R*.96,R*.5-(o.smile?4:0)]],'#6b2b28',3);c.restore();
  if(K.kind=='girl')for(let i=0;i<6;i++){c.fillStyle=K.hair;c.beginPath();c.ellipse(-24-i*1.5+Math.sin(p+i*.4)*4*am,-h*.84+i*17,10,11,0,0,TAU);c.fill();if(i==5){c.fillStyle='#eee';c.beginPath();c.ellipse(-32,-h*.84+i*17+8,12,6,.4,0,TAU);c.fill()}}
  if(K.kind=='adult')for(let i=0;i<10;i++){c.fillStyle=K.hair;c.beginPath();c.ellipse(-26-i*.8+Math.sin(p+i*.3)*4*am,-h*.85+i*19,14-i*.5,13,0,0,TAU);c.fill()}
  // arm: holding umbrella or swinging
  const sl=K.kind=='adult'?K.top:K.top;if(o.hold){limb(c,4,-h*.74,.75,h*.15,2.55,h*.14,26,mix(sl,'#101424',.12),K.kind=='adult'?K.skin:sl);c.fillStyle=K.skin;c.beginPath();c.arc(4+Math.sin(.75)*h*.15+Math.sin(2.55)*h*.14,-h*.74+Math.cos(.75)*h*.15+Math.cos(2.55)*h*.14,13,0,TAU);c.fill()}
  else if(o.reach){const a=1.35*o.reach;const e=limb(c,4,-h*.74,a*.8,h*.15,a*1.15,h*.15,26,mix(sl,'#101424',.12),K.skin);c.fillStyle=K.skin;c.beginPath();c.ellipse(e[0]+8,e[1],16,9,-.2,0,TAU);c.fill()}
  else if(o.hug){limb(c,4,-h*.74,.35,h*.15,1.9,h*.12,24,mix(sl,'#101424',.12),sl)}
  else {const e=limb(c,2,-h*.74,-arm,h*.16,-arm+.25,h*.15,24,mix(sl,'#101424',.12),K.kind=='girl'?sl:K.skin);c.fillStyle=K.skin;c.beginPath();c.arc(...e,11,0,TAU);c.fill()}
  c.restore()}
function back(c,K,x,y,s,ph,o={}){ // seen from behind
  c.save();c.translate(x,y);c.scale(s,s);const h=K.h,sw=Math.sin(ph*TAU),bob=Math.abs(Math.cos(ph*TAU))*6;c.translate(sw*3,-bob);
  for(const f of [-1,1]){const lift=Math.max(0,f*sw)*26,col=K.kind=='girl'?K.skin:K.bot;S(c,[[f*22,-h*.42],[f*20,-h*.2],[f*21,-14-lift]],col,K.kind=='adult'?40:28);P(c,[[f*21-15,-18-lift],[f*21-17,8-lift],[f*21+17,8-lift],[f*21+15,-18-lift]],'#17151b')}
  if(K.kind=='girl')P(c,[[-50,-h*.54],[-78+sw*5,-h*.25],[0,-h*.225,78+sw*5,-h*.25],[50,-h*.54]],lg(c,-70,0,70,0,[0,mix(K.bot,'#7d97cc',.25)],[1,mix(K.bot,'#05070f',.4)]));
  if(K.kind=='adult')P(c,[[-58,-h*.55],[-76+sw*5,-h*.24],[0,-h*.215,76+sw*5,-h*.24],[58,-h*.55]],mix(K.top,'#10141f',.12));
  const w=K.kind=='adult'?74:62;P(c,[[-w*.5,-h*.8],[-w,-h*.78,-w*1.1,-h*.7,-w*.86,-h*.5],[w*.86,-h*.5],[w*1.1,-h*.7,w,-h*.78,w*.5,-h*.8]],lg(c,-w,0,w,0,[0,mix(K.top,'#ffffff',.1)],[1,mix(K.top,'#101424',.42)]));
  for(const f of [-1,1]){const a=f*.13+sw*.1*f;if(!(o.hold==f)){S(c,[[f*w*.92,-h*.75],[f*(w+14),-h*.6],[f*(w+8)+sw*8,-h*.47]],mix(K.top,'#101424',f>0?.35:.1),24);c.fillStyle=K.skin;c.beginPath();c.arc(f*(w+8)+sw*8,-h*.455,11,0,TAU);c.fill()}else{S(c,[[f*w*.92,-h*.75],[f*(w+16),-h*.62],[f*w*.6,-h*.68]],mix(K.top,'#101424',.2),24)}}
  if(K.kind!='adult')P(c,[[-44,-h*.76],[-56,-h*.6,-50,-h*.48,-40,-h*.47],[40,-h*.47],[50,-h*.48,56,-h*.6,44,-h*.76]],lg(c,-50,0,50,0,[0,'#7a6248'],[1,'#3a2d22']));
  P(c,[[-13,-h*.86],[-16,-h*.78],[16,-h*.78],[13,-h*.86]],mix(K.skin,'#2a120c',.4));
  c.fillStyle=K.hair;c.beginPath();c.ellipse(0,-h*.905,h*.076,h*.088,0,0,TAU);c.fill();
  if(K.kind=='girl')for(const f of [-1,1])for(let i=0;i<6;i++){c.fillStyle=K.hair;c.beginPath();c.ellipse(f*(36+i),-h*.86+i*17,10,11,0,0,TAU);c.fill();if(i==5){c.fillStyle='#eee';c.beginPath();c.ellipse(f*41,-h*.86+i*17+8,14,6,0,0,TAU);c.fill()}}
  if(K.kind=='adult')for(let i=0;i<13;i++){c.fillStyle=i%2?K.hair:'#2c1d22';c.beginPath();c.ellipse(sw*i*.6,-h*.84+i*18,16-i*.55,13,(i%2?-.4:.4),0,TAU);c.fill()}
  c.restore()}
// front standing figure with small readable face (feet at 0,0)
function front(c,K,x,y,s,st={}){c.save();c.translate(x,y);c.scale(s,s);const h=K.h;
  for(const f of [-1,1]){S(c,[[f*20,-h*.42],[f*19,-14]],K.kind=='girl'?K.skin:K.bot,K.kind=='adult'?38:27);P(c,[[f*20-15,-18],[f*20-18,8],[f*20+18,8],[f*20+15,-18]],'#17151b')}
  if(K.kind=='girl')P(c,[[-48,-h*.54],[-74,-h*.25],[0,-h*.225,74,-h*.25],[48,-h*.54]],lg(c,-70,0,70,0,[0,mix(K.bot,'#7d97cc',.25)],[1,mix(K.bot,'#05070f',.4)]));
  const w=K.kind=='adult'?72:60;P(c,[[-w*.5,-h*.8],[-w,-h*.78,-w*1.05,-h*.7,-w*.84,-h*.5],[w*.84,-h*.5],[w*1.05,-h*.7,w,-h*.78,w*.5,-h*.8]],lg(c,-w,0,w,0,[0,mix(K.top,'#ffffff',.1)],[1,mix(K.top,'#101424',.42)]));
  if(K.kind=='girl')P(c,[[-34,-h*.77],[-50,-h*.5],[50,-h*.5],[34,-h*.77],[20,-h*.68,-20,-h*.68,-34,-h*.77]],K.bot);
  if(st.hug){S(c,[[-w*.95,-h*.74],[-w-8,-h*.62],[24,-h*.6]],mix(K.top,'#101424',.12),24);S(c,[[w*.95,-h*.74],[w+8,-h*.62],[-24,-h*.63]],mix(K.top,'#101424',.3),24)}
  else if(st.bagUp){for(const f of [-1,1])S(c,[[f*w*.92,-h*.75],[f*(w+20),-h*.86],[f*34,-h*1.02]],mix(K.top,'#101424',f>0?.35:.1),22);P(c,[[-62,-h*1.1],[62,-h*1.1],[70,-h*1.0],[-70,-h*1.0]],'#6b5138')}
  else for(const f of [-1,1]){S(c,[[f*w*.92,-h*.75],[f*(w+12),-h*.6],[f*(w+4),-h*.46]],mix(K.top,'#101424',f>0?.35:.1),23);c.fillStyle=K.skin;c.beginPath();c.arc(f*(w+4),-h*.445,11,0,TAU);c.fill()}
  P(c,[[-13,-h*.86],[-16,-h*.775],[16,-h*.775],[13,-h*.86]],mix(K.skin,'#2a120c',.45));
  if(K.kind!='boy'){const f=K.kind=='adult'?ADULT:GIRL;const o=cv(10,10);c.save();c.beginPath();c.rect(-200,-h*1.3,400,h*.5+h*.02);c.clip();miniHead(c,f,0,-h*.895,h*.00036*1.0,st);c.restore()}
  else{const R=h*.075;c.fillStyle=K.skin;c.beginPath();c.ellipse(0,-h*.9,R*.92,R*1.12,0,0,TAU);c.fill();P(c,[[-R,-h*.9],[-R*1.1,-h*.9-R*1.5,R*1.1,-h*.9-R*1.5,R,-h*.9],[R*.7,-h*.9-R*.6,-R*.6,-h*.9-R*.7,-R,-h*.9]],K.hair);for(const f of [-1,1]){c.fillStyle='#160a0a';c.beginPath();c.ellipse(f*R*.38,-h*.9+2,4.5,5.5,0,0,TAU);c.fill();S(c,[[f*R*.2,-h*.9-11],[f*R*.6,-h*.9-10]],'#160a0a',3)}S(c,[[-8,-h*.9+R*.6],[0,-h*.9+R*.56,8,-h*.9+R*.6]],'#6b2b28',3)}
  c.restore()}
function miniHead(c,K,x,y,k,st){ // the full face rig, cropped above the collar
  const s=k*1;c.save();c.beginPath();c.rect(x-420*s,y-420*s,840*s,420*s+205*s);c.clip();head(c,K,st,x,y,s*1.0);c.restore();
  if(K.style=='plaits')for(const f of [-1,1])for(let i=0;i<5;i++){c.fillStyle=K.hair;c.beginPath();c.ellipse(x+f*150*s,y+(130+i*42)*s,20*s*1.3,24*s,0,0,TAU);c.fill();if(i==4){c.fillStyle='#eee';c.beginPath();c.ellipse(x+f*150*s,y+(160+i*42)*s,34*s,14*s,0,0,TAU);c.fill()}}}
// ---------- finishing ----------
const _g=[];function grain(m,f){if(!_g.length)for(let k=0;k<4;k++){const c=cv(540,960),d=c.createImageData(540,960),r=rng(k+77);for(let i=0;i<d.data.length;i+=4){const v=128+(r()-.5)*120;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}c.putImageData(d,0,0);_g.push(c.canvas)}m.save();m.globalCompositeOperation='overlay';m.globalAlpha=.11;m.drawImage(_g[Math.floor(f/2)%4],0,0,W,H);m.restore()}
function vig(m,a=.6,cx=540,cy=820){m.save();const g=m.createRadialGradient(cx,cy,420,cx,cy,1300);g.addColorStop(0,'rgba(4,5,14,0)');g.addColorStop(1,`rgba(4,5,14,${a})`);m.fillStyle=g;m.fillRect(0,0,W,H);m.restore()}
function tint(m,col,a,op='multiply'){m.save();m.globalCompositeOperation=op;m.globalAlpha=a;m.fillStyle=col;m.fillRect(0,0,W,H);m.restore()}
const HZ={k:1,dx:0,dy:0,b:1};function ECU(k,dy=0,dx=0){HZ.k=k;HZ.dx=dx;HZ.dy=dy;HZ.b=1+(k-1)*.55}
function cam(m,z,fx=540,fy=800,dx=0,dy=0){z*=HZ.b;m.translate(540+dx,960+dy);m.scale(z,z);m.translate(-540,-960);m.translate((540-fx)*(1-1/z),(960-fy)*(1-1/z))}
function put(m,img,dx=0,dy=0,z=1){const w=img.width*z,h=img.height*z;m.drawImage(img,540-w/2+dx,960-h/2+dy,w,h)}
