// Shared helpers and prop builders for the 3D sets.
import * as T from './assets/three.module.js';
export { T };
export const C={night:0x0d2230,deep:0x234541,teal:0x12876e,gold:0xe2bb5e,coral:0xdb8468,cream:0xf6f2e8,leaf:0x6fae8b,water:0x62a6af,madder:0xbd7488,mint:0xdcefea};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,t)=>a+(b-a)*t, sst=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export const eo=x=>1-Math.pow(1-clamp(x),3), eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}, back=x=>{x=clamp(x);const c=1.5;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
export const tex=(c,rep)=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;if(rep){t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(...rep)}return t};
const R=rng(7);
// stippled grain, echoing the texture of the academy's own illustrations
export const grain=(base,dark,n=9000,s=512)=>cv(s,s,(g)=>{g.fillStyle=base;g.fillRect(0,0,s,s);for(let i=0;i<n;i++){g.fillStyle=R()>.5?dark:'#ffffff';g.globalAlpha=.05+R()*.13;const r=.6+R()*1.3;g.fillRect(R()*s,R()*s,r,r)}g.globalAlpha=1});
export const std=(o)=>new T.MeshStandardMaterial({roughness:.85,metalness:0,...o});
export const gmat=(hex,rep=[2,2],o={})=>{const c='#'+new T.Color(hex).getHexString();return std({map:tex(grain(c,'#10252b'),rep),...o})};
export const mesh=(g,m,p=[0,0,0],r=[0,0,0],sh=true)=>{const x=new T.Mesh(g,m);x.position.set(...p);x.rotation.set(...r);x.castShadow=x.receiveShadow=sh;return x};
export const box=(w,h,d,m,p,r,sh)=>mesh(new T.BoxGeometry(w,h,d),m,p,r,sh);
export const glowTex=tex(cv(256,256,(g)=>{const r=g.createRadialGradient(128,128,0,128,128,128);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.18,'rgba(255,255,255,.5)');r.addColorStop(.45,'rgba(255,255,255,.14)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,256,256)}));
export const glow=(hex,s,p,o=.6)=>{const m=new T.Sprite(new T.SpriteMaterial({map:glowTex,color:hex,transparent:true,opacity:o,depthWrite:false,blending:T.AdditiveBlending,fog:false}));m.scale.set(s,s,1);m.position.set(...p);return m};
export const sky=(top,mid,bot)=>{const m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{a:{value:new T.Color(top)},b:{value:new T.Color(mid)},c:{value:new T.Color(bot)}},vertexShader:'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 a,b,c;varying vec3 v;void main(){float h=clamp(v.y*2.2+.12,0.,1.);vec3 k=h<.35?mix(c,b,smoothstep(0.,.35,h)):mix(b,a,smoothstep(.35,1.,h));gl_FragColor=vec4(k,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'});const s=new T.Mesh(new T.SphereGeometry(180,24,16),m);s.frustumCulled=false;return s};
export function setSky(s,top,mid,bot){s.material.uniforms.a.value.copy(top);s.material.uniforms.b.value.copy(mid);s.material.uniforms.c.value.copy(bot)}
export const mixc=(a,b,t)=>new T.Color(a).lerp(new T.Color(b),t);
// coconut palm: one merged geometry
export function palmGeo(seed){const r=rng(seed),pos=[],col=[],tr=new T.Color(0x6b5a48),lf=new T.Color(0x3f8567);const H=3.6+r()*1.2,lean=(r()-.5)*1.4;
 const tri=(a,b,c,k)=>{for(const p of[a,b,c]){pos.push(...p);col.push(k.r,k.g,k.b)}};const pt=(t,a,w)=>{const x=lean*t*t,y=H*t;return[x+Math.cos(a)*w,y,Math.sin(a)*w]};
 for(let i=0;i<8;i++)for(let j=0;j<6;j++){const t0=i/8,t1=(i+1)/8,a0=j/6*6.283,a1=(j+1)/6*6.283,w0=.13-.06*t0,w1=.13-.06*t1;const k=tr.clone().multiplyScalar(i%2?.85:1.05);tri(pt(t0,a0,w0),pt(t1,a0,w1),pt(t1,a1,w1),k);tri(pt(t0,a0,w0),pt(t1,a1,w1),pt(t0,a1,w0),k)}
 const top=[lean,H,0];for(let f=0;f<11;f++){const a=f/11*6.283+r()*.4,L=1.7+r()*.5,up=.55+r()*.35,N=13;const P=t=>[top[0]+Math.cos(a)*L*t,top[1]+up*t-1.55*t*t,top[2]+Math.sin(a)*L*t];
  for(let i=1;i<N;i++){const t=i/N,p=P(t),q=P(t+.07),w=.42*Math.sin(Math.PI*Math.pow(t,.7))+.06,nx=-Math.sin(a),nz=Math.cos(a),k=lf.clone().multiplyScalar(.7+.5*r());for(const s of[-1,1])tri(p,q,[p[0]+nx*w*s+Math.cos(a)*.16,p[1]-.26*w-.05,p[2]+nz*w*s+Math.sin(a)*.16],k)}}
 for(let i=0;i<4;i++){const a=i*1.6,c=new T.Color(0x9c7b3c),x=top[0]+Math.cos(a)*.13,z=top[2]+Math.sin(a)*.13,y=top[1]-.14,s=.09;tri([x-s,y,z],[x+s,y,z],[x,y+s*1.4,z],c);tri([x-s,y,z],[x,y-s,z],[x+s,y,z],c)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.computeVertexNormals();return g}
const palmMat=std({vertexColors:true,side:T.DoubleSide,roughness:.9});
const palmGeos=[11,23,37,51].map(palmGeo);
export const palm=(i,p,s=1,ry=0)=>{const m=mesh(palmGeos[i%4],palmMat,p,[0,ry,0]);m.scale.setScalar(s);return m};
export const tile=(()=>{const c=cv(256,256,(g)=>{g.fillStyle='#c4674d';g.fillRect(0,0,256,256);for(let y=0;y<16;y++)for(let x=0;x<16;x++){const v=R();g.fillStyle=v>.6?'#d47b5e':v>.25?'#bd5f47':'#a9523d';g.fillRect(x*16+(y%2)*8,y*16,14,13);g.fillStyle='rgba(40,20,20,.45)';g.fillRect(x*16+(y%2)*8,y*16+13,16,3)}});return c})();
// hipped clay-tile roof
export function roof(w,d,h,ov=.35){const W=w/2+ov,D=d/2+ov,r=Math.max(.05,W-D*.8);const v=[[-W,0,D],[W,0,D],[r,h,0],[-r,h,0],[W,0,-D],[-W,0,-D]];const q=[[0,1,2,3],[4,5,3,2]],p=[],u=[];const add=(i,uv)=>{p.push(...v[i]);u.push(...uv)};
 for(const f of q){const a=[[0,0],[2*W,0],[W+r,D*1.3],[W-r,D*1.3]];for(const k of[0,1,2,0,2,3])add(f[k],a[k])}for(const f of[[1,4,2],[5,0,3]]){const a=[[0,0],[2*D,0],[D,D*1.3]];for(const k of[0,1,2])add(f[k],a[k])}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.computeVertexNormals();return g}
export const roofMat=std({map:tex(tile,[.55,.55]),side:T.DoubleSide,roughness:.8});
// ---- people, seen only as silhouettes behind lit windows ----
export function person(g,kind,x,y,s,t){g.save();g.translate(x,y);g.scale(s,s);g.fillStyle='#1d2a2b';const nod=Math.sin(t*1.1)*1.2;
 const el=(a,b,c,d,r=0)=>{g.beginPath();g.ellipse(a,b,c,d,r,0,7);g.fill()};
 // torso, leaning over a desk, facing right
 g.beginPath();g.moveTo(-46,100);g.bezierCurveTo(-56,40,-44,-6,-14,-20);g.bezierCurveTo(8,-22,22,-4,26,20);g.lineTo(34,100);g.fill();
 // arm to the page
 g.lineWidth=15;g.lineCap='round';g.strokeStyle='#1d2a2b';g.beginPath();g.moveTo(8,4);g.quadraticCurveTo(26,54,62,56+Math.sin(t*2.3)*1.2);g.stroke();g.lineWidth=11;g.beginPath();g.moveTo(-2,16);g.quadraticCurveTo(24,72,54,66);g.stroke();
 g.translate(8,-18);g.rotate(.30+nod*.012+(kind==='tired'?.18*Math.max(0,Math.sin(t*1.3)):0));
 g.fillRect(-9,-14,17,24); // neck
 el(3,-36,20,24,.08); // head
 g.beginPath();g.moveTo(20,-42);g.quadraticCurveTo(29,-33,22,-29);g.lineTo(18,-22);g.fill(); // nose
 if(kind==='woman'||kind==='tired'){el(-6,-44,22,21,-.3);g.lineWidth=11;g.beginPath();g.moveTo(-19,-34);g.bezierCurveTo(-34,-10,-30,14,-34,42);g.stroke();el(-34,46,5,9)}
 else if(kind==='mother'){el(-5,-44,22,20,-.3);el(-26,-34,12,12)}
 else{el(-1,-50,20,13,-.15)}
 g.restore()}
export function studyWindow(kind){const c=cv(360,360,()=>{}),g=c.getContext('2d'),tx=tex(c);return{tex:tx,draw(t,k=1){const r=g.createRadialGradient(262,200,10,220,200,300);r.addColorStop(0,'#fff0c4');r.addColorStop(.35,'#f6cf83');r.addColorStop(1,'#a9713c');g.fillStyle=r;g.fillRect(0,0,360,360);
  g.fillStyle='rgba(120,74,40,.35)';g.fillRect(26,36,74,8);for(let i=0;i<6;i++)g.fillRect(32+i*11,10+((i*7)%9),8,26-((i*7)%9));
  if(kind==='mother'){g.fillStyle='rgba(60,40,30,.55)';for(let i=0;i<4;i++){g.beginPath();g.ellipse(128+i*38,34,13,16-i*2,0,0,Math.PI);g.fill();g.fillRect(127+i*38,8,2,28)}}
  person(g,kind,150,206,1.35,t);
  g.fillStyle='#1d2a2b';g.fillRect(0,300,360,60);g.save();g.translate(254,292);g.rotate(-.06);g.fillRect(-46,0,92,8);g.restore();
  g.fillRect(306,214,6,86);g.fillRect(292,294,36,8);g.beginPath();g.moveTo(286,216);g.lineTo(332,216);g.lineTo(320,186);g.lineTo(298,186);g.fill();
  tx.needsUpdate=true}}}
export function barsWindow(w,h,mapTex,frame=0x4a3a30){const G=new T.Group(),fm=gmat(frame,[1,1]);const pane=mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:mapTex,color:0xffffff}),[0,0,0],[0,0,0],false);G.add(pane);G.pane=pane;
 const f=.07*Math.max(w,h);for(const s of[-1,1]){G.add(box(f,h+f*2,.12,fm,[s*(w/2+f/2),0,.05]));G.add(box(w+f*2,f,.12,fm,[0,s*(h/2+f/2),.05]))}
 for(let i=1;i<6;i++)G.add(box(.022*w,h,.03,fm,[-w/2+w*i/6,0,.06]));G.add(box(w,.025*h,.035,fm,[0,h*.12,.06]));G.add(box(w+f*3.4,f*.7,.26,fm,[0,-h/2-f*1.2,.1]));return G}
export function rain(n,area,seed=3){const r=rng(seed),b=[];for(let i=0;i<n;i++)b.push([(r()-.5)*area[0],r()*area[1],(r()-.5)*area[2],.7+r()*.6]);const g=new T.BufferGeometry(),p=new Float32Array(n*6);g.setAttribute('position',new T.BufferAttribute(p,3));const m=new T.LineSegments(g,new T.LineBasicMaterial({color:0xa9c9d4,transparent:true,opacity:.28,fog:false}));m.frustumCulled=false;m.upd=t=>{for(let i=0;i<n;i++){const q=b[i],y=(((q[1]-t*11*q[3])%area[1])+area[1])%area[1];p.set([q[0]+y*.05,y,q[2],q[0]+y*.05+.02,y+.34*q[3],q[2]],i*6)}g.attributes.position.needsUpdate=true};return m}
export const load=u=>new Promise((ok,no)=>{const i=new Image;i.onload=()=>ok(i);i.onerror=no;i.src=u});
export function phone(){const W=.78,H=1.6,r=.1,sh=new T.Shape();const rr=(s,w,h,r)=>{s.moveTo(-w/2+r,-h/2);s.lineTo(w/2-r,-h/2);s.absarc(w/2-r,-h/2+r,r,-Math.PI/2,0);s.lineTo(w/2,h/2-r);s.absarc(w/2-r,h/2-r,r,0,Math.PI/2);s.lineTo(-w/2+r,h/2);s.absarc(-w/2+r,h/2-r,r,Math.PI/2,Math.PI);s.lineTo(-w/2,-h/2+r);s.absarc(-w/2+r,-h/2+r,r,Math.PI,Math.PI*1.5)};rr(sh,W+.05,H+.05,r+.02);
 const G=new T.Group();const body=mesh(new T.ExtrudeGeometry(sh,{depth:.05,bevelEnabled:true,bevelSize:.014,bevelThickness:.014,bevelSegments:4,curveSegments:14}),std({color:0x18292b,roughness:.3,metalness:.65}),[0,0,-.066]);G.add(body);
 const c=cv(780,1600,()=>{}),g=c.getContext('2d'),t=tex(c);t.generateMipmaps=true;const scr=mesh(new T.PlaneGeometry(W,H),new T.MeshBasicMaterial({map:t,transparent:true,toneMapped:false}),[0,0,.0015],[0,0,0],false);G.add(scr);
 G.g=g;G.scr=scr;G.paint=f=>{g.save();g.clearRect(0,0,780,1600);g.beginPath();g.roundRect(0,0,780,1600,98);g.clip();g.fillStyle='#FFFEFC';g.fillRect(0,0,780,1600);f(g);g.restore();t.needsUpdate=true};return G}
