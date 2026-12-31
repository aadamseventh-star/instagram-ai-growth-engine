// usage: node shot.mjs outPrefix t1,t2,...   (stills)
import {createRequire} from 'module';import fs from 'fs';const require=createRequire('/opt/node22/lib/node_modules/');const {chromium}=require('playwright');
const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
const d=new URL('.',import.meta.url).pathname;await p.setContent('<body></body>');
await p.addScriptTag({content:fs.readFileSync(d+'engine.js','utf8')});
await p.addScriptTag({content:'const TL='+fs.readFileSync(d+'tl_C.json','utf8')+';'});
await p.addScriptTag({content:fs.readFileSync(d+(process.env.SC||'scenes.js'),'utf8')});
for(const t of process.argv[3].split(',')){const s=Date.now();const u=await p.evaluate(t=>{const c=frame(+t);return c.toDataURL('image/jpeg',.9)},t);fs.writeFileSync(`${process.argv[2]}${t}.jpg`,Buffer.from(u.split(',')[1],'base64'));if(process.env.V)console.log(t,Date.now()-s)}
await b.close();
