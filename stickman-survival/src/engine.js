// eased scales can undershoot zero by a rounding error: clamp radii
for(const C of [CanvasRenderingContext2D,window.OffscreenCanvasRenderingContext2D].filter(Boolean)){const P=C.prototype,a=P.arc,e=P.ellipse,r=P.roundRect;P.arc=function(x,y,R,...z){return a.call(this,x,y,Math.max(0,R),...z)};P.ellipse=function(x,y,A,B,...z){return e.call(this,x,y,Math.max(0,A),Math.max(0,B),...z)};P.roundRect=function(x,y,w,h,R){return r.call(this,x,y,w,h,Array.isArray(R)?R.map(v=>Math.max(0,v)):Math.max(0,R||0))}}
// Stateless stickman engine: every frame is a pure function of time.
const W=1080,H=1920,TAU=Math.PI*2,PI=Math.PI;
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,k)=>a+(b-a)*k;
const ss=x=>{x=cl(x);return x*x*(3-2*x)}, eo=x=>1-Math.pow(1-cl(x),3), ei=x=>Math.pow(cl(x),2.4), lin=x=>cl(x);
const bk=x=>{x=cl(x)-1;return x*x*(2.7*x+1.7)+1};
const seg=(t,a,b)=>cl((t-a)/(b-a));
const rnd=n=>{const s=Math.sin(n*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const mix=(a,b,k)=>typeof a==='number'?lerp(a,b,k):Array.isArray(a)?a.map((v,i)=>lerp(v,b[i],k)):Object.fromEntries(Object.keys(a).map(q=>[q,mix(a[q],b[q]??a[q],k)]));
function kf(t,ks){if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<ks[i][0]){const a=ks[i-1],b=ks[i];return mix(a[1],b[1],(b[2]||ss)((t-a[0])/(b[0]-a[0])))}return ks[ks.length-1][1]}
const P=(o={})=>({hx:0,hy:62,ln:0,ht:0,lf:[-12,0],rf:[12,0],lh:[-15,44],rh:[15,44],...o});
// planted-foot gait: feet never slide because stance travel equals body travel
function gait(d,C=90,f=.5,lift=14,lean=.08,arm=24,bob=4){const ft=o=>{let p=((d/C+o)%1+1)%1,L=f*C;if(p<f)return[L/2-p*C,0];const q=(p-f)/(1-f);return[lerp(-L/2,L/2,ss(q)),-lift*Math.sin(PI*q)]};
 const a=Math.sin(d/C*TAU);return P({hx:0,hy:59-bob*Math.abs(Math.cos(d/C*TAU)),ln:lean,lf:ft(0),rf:ft(.5),lh:[-a*arm+lean*20,38-Math.abs(a)*8],rh:[a*arm+lean*20,38-Math.abs(a)*8]})}
function ik(a,b,l,bend){let dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||.01,m=l*2-.3;if(d>m){b=[a[0]+dx/d*m,a[1]+dy/d*m];dx=b[0]-a[0];dy=b[1]-a[1];d=m}
 const h=Math.sqrt(Math.max(0,l*l-d*d/4));return[[(a[0]+b[0])/2-dy/d*h*bend,(a[1]+b[1])/2+dx/d*h*bend],b]}
function mk(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));return c}
const glowS=(r,g,b)=>mk(512,512,c=>{const q=c.createRadialGradient(256,256,0,256,256,256);q.addColorStop(0,`rgba(${r},${g},${b},1)`);q.addColorStop(.25,`rgba(${r},${g},${b},.45)`);q.addColorStop(.6,`rgba(${r},${g},${b},.1)`);q.addColorStop(1,`rgba(${r},${g},${b},0)`);c.fillStyle=q;c.fillRect(0,0,512,512)});
const G={w:glowS(255,255,255),b:glowS(110,150,255),o:glowS(255,140,40),y:glowS(255,220,130),r:glowS(255,60,15)};
const SHADE=mk(256,128,c=>{c.scale(2,1);const q=c.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(5,9,24,1)');q.addColorStop(.55,'rgba(5,9,24,.8)');q.addColorStop(1,'rgba(5,9,24,0)');c.fillStyle=q;c.fillRect(0,0,128,128)});
const SMK=mk(128,128,c=>{const q=c.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(20,16,24,.8)');q.addColorStop(1,'rgba(20,16,24,0)');c.fillStyle=q;c.fillRect(0,0,128,128)});
const GRAIN=mk(540,960,c=>{const d=c.createImageData(540,960);for(let i=0;i<d.data.length;i+=4){const v=rnd(i*.37)*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=11}c.putImageData(d,0,0)});
const MOON=mk(640,640,c=>{c.beginPath();c.arc(320,320,316,0,TAU);c.clip();const q=c.createRadialGradient(260,240,30,320,320,330);q.addColorStop(0,'#fffef6');q.addColorStop(.7,'#eceadf');q.addColorStop(1,'#bfc3cc');c.fillStyle=q;c.fillRect(0,0,640,640);
 for(let i=0;i<70;i++){const a=rnd(i)*TAU,r=Math.pow(rnd(i+90),.6)*300,s=10+rnd(i+200)*70;if(r<150&&s>40)continue;c.fillStyle=`rgba(120,125,140,${.05+rnd(i+9)*.09})`;c.beginPath();c.ellipse(320+Math.cos(a)*r,320+Math.sin(a)*r,s,s*.8,a,0,TAU);c.fill()}});
const VIG=mk(W,H,c=>{const q=c.createRadialGradient(540,900,520,540,960,1250);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(0,0,5,.72)');c.fillStyle=q;c.fillRect(0,0,W,H)});
function glow(c,s,x,y,r,a=1){c.save();c.globalCompositeOperation='lighter';c.globalAlpha*=cl(a);c.drawImage(G[s],x-r,y-r,r*2,r*2);c.restore()}
function sky(c,red=0,hor=H){const q=c.createLinearGradient(0,0,0,hor);const m=(a,b)=>`rgb(${a.map((v,i)=>Math.round(lerp(v,b[i],red)))})`;q.addColorStop(0,m([4,7,20],[14,5,14]));q.addColorStop(.6,m([12,22,56],[70,14,16]));q.addColorStop(1,m([28,48,100],[170,42,20]));c.fillStyle=q;c.fillRect(-W,-H,W*3,H*4);
 for(let i=0;i<110;i++){c.fillStyle=`rgba(220,230,255,${.15+rnd(i+5)*.6*(1-red)})`;const s=1+rnd(i+77)*2.4;c.fillRect(rnd(i)*W*1.4-W*.2,rnd(i+300)*hor*.85,s,s)}}
function clouds(c,t,y,red=0){c.save();for(let i=0;i<9;i++){c.globalAlpha=.1;const x=((rnd(i+40)*1800+t*(14+i*3))%1900)-400;c.drawImage(red>.5?G.r:G.b,x-200,y+rnd(i)*360,820,70+rnd(i+3)*60)}c.restore()}
function moon(c,x,y,r,red=0){glow(c,red>.5?'o':'b',x,y,r*3.1,.55);glow(c,'w',x,y,r*1.6,.4);c.drawImage(MOON,x-r,y-r,r*2,r*2);if(red){c.save();c.globalCompositeOperation='multiply';c.globalAlpha=red;c.fillStyle='#ff9a6a';c.beginPath();c.arc(x,y,r,0,TAU);c.fill();c.restore()}}
function moonNum(c,x,y,r,n,l){c.fillStyle='#0b0e18';c.textAlign='center';c.font=`800 ${r*(n>=9999?.45:.56)}px Inter`;c.fillText(Math.round(n).toLocaleString('en-US'),x,y+r*.1);c.font=`800 ${r*.2}px Inter`;c.fillText(l,x,y+r*.4)}
function flame(c,x,y,s,t,sd=0,n=16){c.save();c.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const ph=(t*(1.1+rnd(i+sd)*.8)+rnd(i*3+sd))%1,px=x+(rnd(i+sd*7)-.5)*s*.8*(1-ph*.6)+Math.sin(t*7+i)*s*.09*ph,py=y-ph*s*1.9,r=s*(.62*(1-ph)+.12);c.globalAlpha=(1-ph)*.75;const g=ph<.28?G.y:ph<.65?G.o:G.r;c.drawImage(g,px-r,py-r*1.3,r*2,r*2.6)}c.restore()}
function embers(c,t,n,x0,y0,w,h,sd=0){c.save();c.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const p=(t*(.16+rnd(i+sd)*.25)+rnd(i+sd+50))%1;c.globalAlpha=Math.sin(p*PI)*.95;const r=4+rnd(i+7)*9;c.drawImage(G.o,x0+rnd(i+sd+9)*w+Math.sin(t*2+i)*40-r,y0-p*h-r,r*2,r*2)}c.restore()}
function man(c,x,y,s,p,o={}){c.save();c.translate(x,y);c.rotate(o.rot||0);c.scale(s*(o.dir||1)*(o.sx||1),s*(o.sy||1));
 const col=o.col||'#f6f8ff',far=o.far||'#b9c2d9',hip=[p.hx,-(p.hy+2.7*ss((p.hy-57.5)/4)*(p.hy<63.5?1:.3))],v=a=>[Math.sin(a),-Math.cos(a)],u=v(p.ln),sh=[hip[0]+u[0]*46,hip[1]+u[1]*46],nk=v(p.ln+p.ht),hd=[sh[0]+nk[0]*21,sh[1]+nk[1]*21];
 const rot=(q)=>[sh[0]+q[0],sh[1]+q[1]],kb=-1,eb=1;
 const [ka,fa]=ik(hip,p.lf,33,kb),[kc,fc]=ik(hip,p.rf,33,kb),[ea,ha]=ik(sh,rot(p.lh),25,o.ebL||eb),[ec,hc]=ik(sh,rot(p.rh),25,o.ebR||eb);
 const L=(a,q,b,k,w=9)=>{c.strokeStyle=k;c.lineWidth=w;c.beginPath();c.moveTo(...a);c.lineTo(...q);c.lineTo(...b);c.stroke()};
 c.lineCap=c.lineJoin='round';if(!o.noglow){c.save();c.globalCompositeOperation='lighter';c.globalAlpha=.17;c.drawImage(G.b,hip[0]-120,hip[1]-150,240,240);c.restore()}
 const j={hip,sh,hd,lh:ha,rh:hc,lf:fa,rf:fc};
 o.back&&o.back(c,j);L(sh,ea,ha,far);L(hip,ka,fa,far);L(hip,kc,fc,col);L(sh,mix(sh,hip,.5),hip,col,10.5);
 c.fillStyle=col;c.beginPath();c.arc(hd[0],hd[1],17,0,TAU);c.fill();
 if(o.band){const w=o.wind??1,T=o.t||0;c.save();c.translate(...hd);c.rotate(p.ln+p.ht);c.strokeStyle='#e4312b';c.lineWidth=6;c.beginPath();c.moveTo(-15.5,-6);c.lineTo(15.5,-6);c.stroke();c.lineWidth=4.5;for(const k of[0,1]){c.beginPath();c.moveTo(-15,-6);c.bezierCurveTo(-26,-8+k*5+Math.sin(T*9+k)*4*w,-34*w,-2+k*8+Math.sin(T*9+1+k)*7,-28-22*w,2+k*11+Math.sin(T*9+2+k)*10+(1-w)*18);c.stroke()}c.restore()}
 if(o.eyes){const e=o.eyes;c.fillStyle='#10131f';for(const k of[-1,1]){c.beginPath();c.ellipse(hd[0]+k*5.6+(e.x||0)*5,hd[1]+1+(e.y||0)*6,2.7*(e.s||1),Math.max(.6,3.7*(e.s||1)*(e.o??1)),0,0,TAU);c.fill()}
  if(e.m){c.strokeStyle='#10131f';c.lineWidth=2;c.beginPath();const mx=hd[0]+(e.x||0)*5,my=hd[1]+9+(e.y||0)*4;if(e.m=='o')c.ellipse(mx,my,2.6,3.2,0,0,TAU);else if(e.m=='s')c.arc(mx,my-3,5,.3,PI-.3);else{c.moveTo(mx-4,my);c.lineTo(mx+4,my)}c.stroke()}}
 if(o.helm){c.save();c.translate(...hd);c.rotate(p.ln+p.ht+(o.helmR||0));c.translate(0,o.helmY||0);c.strokeStyle='#b3201c';c.lineWidth=8;c.lineCap='butt';c.beginPath();c.arc(0,-3,25,-PI*.98,-PI*.1);c.stroke();c.fillStyle='#9aa1b3';c.beginPath();c.arc(0,-3,20,PI,0);c.lineTo(21,3);c.lineTo(-21,3);c.fill();c.fillStyle='#cfd5e2';c.beginPath();c.arc(-3,-6,13,PI*1.05,PI*1.6);c.lineTo(-3,-6);c.fill();c.fillStyle='#7d8496';c.fillRect(-21,1,7,13);c.restore()}
 o.front&&o.front(c,j);
 L(sh,ec,hc,col);o.top&&o.top(c,j);c.restore();return j}
const roman=(o={})=>({col:'#aeb7cd',far:'#77809a',helm:1,noglow:1,...o});
function shield(c,x,y,s=1){c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#8e1c1a';c.strokeStyle='#d7a94a';c.lineWidth=4;c.beginPath();c.roundRect(-21,-36,42,72,9);c.fill();c.stroke();c.beginPath();c.moveTo(0,-32);c.lineTo(0,32);c.moveTo(-17,0);c.lineTo(17,0);c.lineWidth=2.5;c.stroke();c.fillStyle='#e8c876';c.beginPath();c.arc(0,0,8,0,TAU);c.fill();c.restore()}
function spear(c,x,y,a=0,l=150){c.save();c.translate(x,y);c.rotate(a);c.strokeStyle='#6e5336';c.lineWidth=4;c.beginPath();c.moveTo(0,l*.4);c.lineTo(0,-l*.6);c.stroke();c.fillStyle='#dfe6f2';c.beginPath();c.moveTo(-5,-l*.6);c.lineTo(0,-l*.6-20);c.lineTo(5,-l*.6);c.fill();c.restore()}
function cleaver(c,x,y,a,s=1){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.fillStyle='#6b4528';c.fillRect(-3.5,-6,7,20);c.fillStyle='#d6deea';c.beginPath();c.roundRect(-6,-42,22,36,3);c.fill();c.fillStyle='#fff';c.fillRect(12,-41,3.5,34);c.fillStyle='#5a6478';c.beginPath();c.arc(-1,-36,2.2,0,TAU);c.fill();c.restore()}
function pan(c,x,y,a,s=1){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.fillStyle='#3a4053';c.strokeStyle='#8d97b0';c.lineWidth=3;c.fillRect(16,-4,38,8);c.beginPath();c.ellipse(0,0,24,20,0,0,TAU);c.fill();c.stroke();c.restore()}
function burst(c,x,y,r,k,n=8,col='255,255,255'){if(k<=0||k>=1)return;c.save();c.lineCap='round';c.strokeStyle=`rgba(${col},${1-k})`;c.lineWidth=9*(1-k)+1;for(let i=0;i<n;i++){const a=i/n*TAU+.3;c.beginPath();c.moveTo(x+Math.cos(a)*r*(.35+k*.4),y+Math.sin(a)*r*(.35+k*.4));c.lineTo(x+Math.cos(a)*r*(.5+k*.6),y+Math.sin(a)*r*(.5+k*.6));c.stroke()}c.restore()}
function dust(c,x,y,s,k,n=10){if(k<=0||k>=1)return;c.save();for(let i=0;i<n;i++){const a=(i/(n-1)-.5)*2,e=eo(k);c.globalAlpha=(1-k)*.35;const r=s*(.25+.35*e)*(.6+rnd(i));c.drawImage(G.w,x+a*s*1.5*e-r,y-rnd(i+3)*s*.6*e-r*.6,r*2,r*1.2)}c.restore()}
function leaf(c,x,y,a,s=1){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.fillStyle='#4f8f4a';c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(9,-9,0,-22);c.quadraticCurveTo(-9,-9,0,0);c.fill();c.restore()}
function vine(c,pts,w=9){c.save();c.lineCap=c.lineJoin='round';for(const[k,u]of[['#1d3a24',w+4],['#3f7a42',w]]){c.strokeStyle=k;c.lineWidth=u;c.beginPath();c.moveTo(...pts[0]);for(let i=1;i<pts.length-1;i++)c.quadraticCurveTo(...pts[i],(pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2);c.lineTo(...pts.at(-1));c.stroke()}for(let i=1;i<pts.length;i++)leaf(c,...pts[i],i*2.1,1.1);c.restore()}
function cap(c,s,t,a,b,y){if(t<a||t>b)return;const k=ss((t-a)/.18)*ss((b-t)/.2);c.save();c.globalAlpha=k;c.textAlign='center';c.font='italic 700 62px CapSerif';c.shadowColor='rgba(0,0,0,.95)';c.shadowBlur=22;c.fillStyle='#fff';s.split('|').forEach((l,i)=>{c.fillText(l,540,y+i*76+(1-k)*14);c.fillText(l,540,y+i*76+(1-k)*14)});c.restore()}
function rock(c,pts,top='#1b2747',bot='#04060f',rim='#6f8fd6',y0=0,y1=H){const q=c.createLinearGradient(0,y0,0,y1);q.addColorStop(0,top);q.addColorStop(1,bot);c.fillStyle=q;c.beginPath();pts.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.closePath();c.fill();if(rim){c.strokeStyle=rim;c.globalAlpha=.55;c.lineWidth=5;c.lineJoin='round';c.stroke();c.globalAlpha=1}}
function cam(c,x,y,z=1,r=0){c.translate(W/2,H/2);c.rotate(r);c.scale(z,z);c.translate(-x,-y)}
const shake=(t,t0,a,d=.35)=>t<t0||t>t0+d?[0,0]:(k=>[Math.sin(t*91)*a*k,Math.cos(t*113)*a*k])(1-(t-t0)/d);
function tent(c,x,y,s,lit=1){c.save();c.translate(x,y);c.scale(s,s);const q=c.createLinearGradient(0,-110,0,0);q.addColorStop(0,'#4a4d66');q.addColorStop(1,'#242840');c.fillStyle=q;c.beginPath();c.moveTo(-120,0);c.lineTo(0,-120);c.lineTo(120,0);c.fill();c.fillStyle=lit?'#c9742f':'#12141f';c.beginPath();c.moveTo(-28,0);c.lineTo(0,-85);c.lineTo(28,0);c.fill();c.restore()}
