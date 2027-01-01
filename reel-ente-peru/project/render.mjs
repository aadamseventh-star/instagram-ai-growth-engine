// node render.mjs out.mp4 firstFrame endFrame [OPEN variant]
import {createRequire} from 'module';import fs from 'fs';import {spawn} from 'child_process';const require=createRequire('/opt/node22/lib/node_modules/');const {chromium}=require('playwright');
const [,,out,a,z,open]=process.argv;const d=new URL('.',import.meta.url).pathname;const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.setContent('<body></body>');await p.evaluate(async b=>{const f=new FontFace('ML','url(data:font/ttf;base64,'+b+')');await f.load();document.fonts.add(f)},fs.readFileSync(d+'../fonts/f2.ttf').toString('base64'));
if(open)await p.evaluate(o=>{window.OPEN=o},open);
for(const c of [fs.readFileSync(d+'engine.js','utf8'),'const TL='+fs.readFileSync(d+'tl_C.json','utf8')+';',fs.readFileSync(d+'kit.js','utf8')+fs.readFileSync(d+'scenes.js','utf8')])await p.addScriptTag({content:c});
const dur=await p.evaluate(()=>DUR),end=Math.min(+z,Math.round(dur*30));
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','11','-threads','1','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],{stdio:['pipe','inherit','inherit']});
const s=Date.now();for(let f=+a;f<end;f++){const u=await p.evaluate(t=>frame(t).toDataURL('image/jpeg',.97),f/30);if(!ff.stdin.write(Buffer.from(u.slice(23),'base64')))await new Promise(r=>ff.stdin.once('drain',r));if((f-a)%60==59)fs.writeFileSync(out+'.log',`${f-a+1}/${end-a} ${((Date.now()-s)/(f-a+1))|0}ms`)}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();fs.writeFileSync(out+'.log','done '+(end-a));
