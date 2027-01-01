// caption PNGs (1080x340 transparent, box centred) ; FONT=manjari|noto|gayathri
import {createRequire} from 'module';import fs from 'fs';const require=createRequire('/opt/node22/lib/node_modules/');const {chromium}=require('playwright');
const F={manjari:['f2',700],noto:['f4',600],gayathri:['f7',700]},d=new URL('.',import.meta.url).pathname;
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:340}});
const caps=JSON.parse(fs.readFileSync(d+'caps.json'));const font=process.env.FONT||'manjari',only=process.env.ONLY?.split(',').map(Number);
await p.setContent(`<style>@font-face{font-family:M;src:url(data:font/ttf;base64,${fs.readFileSync(d+'../fonts/'+F[font][0]+'.ttf').toString('base64')})}body{margin:0;background:transparent;width:1080px;height:340px;display:flex;align-items:center;justify-content:center}
#c{font:56px/1.42 M;max-width:764px;padding:${font=='manjari'?'20px 38px 12px':'14px 38px 16px'};text-align:center;color:#fff3e2;background:rgba(12,14,26,.56);border-radius:26px;text-shadow:0 2px 8px rgba(0,0,0,.65);text-wrap:balance}b{font-weight:inherit;color:#ffa58f}.k2{color:#ffd37a}</style><div id=c lang=ml></div>`);
await p.evaluate(()=>document.fonts.load('58px M','മലയാളം'));let bad=0;
for(let i=0;i<caps.length;i++){if(only&&!only.includes(i))continue;const r=await p.evaluate(w=>{c.innerHTML=w.map(([t,e])=>e?`<b class=k${e}>${t}</b>`:t).join(' ');c.style.width='';const g=document.createRange();g.selectNodeContents(c);c.style.width=Math.ceil(Math.max(...[...g.getClientRects()].map(r=>r.right))-Math.min(...[...g.getClientRects()].map(r=>r.left)))+2+'px';const q=c.getBoundingClientRect();return [q.width|0,q.height|0]},caps[i].w);if(r[1]>205||r[0]>845){bad++;console.log('LAYOUT',i,r)}await p.screenshot({path:`${process.argv[2]}${String(i).padStart(2,'0')}.png`,omitBackground:true})}
console.log(font,'done; >2 lines or too wide:',bad);await b.close();
