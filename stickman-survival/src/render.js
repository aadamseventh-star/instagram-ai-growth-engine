// node render.js sheet out.jpg t1,t2..   |  node render.js video out.mp4 [fps] [workers]
const {chromium}=require('playwright'),{spawn,execSync}=require('child_process'),fs=require('fs'),path=require('path');
const [,,V,mode,out,a3,a4]=process.argv;const url='file://'+path.join(__dirname,'index.html')+'?v='+V+'#r';
const open=async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();p.on('pageerror',e=>console.error('ERR',e.message));await p.goto(url);await p.evaluate(()=>window.ready.then(()=>1));return[b,p]};
(async()=>{
if(mode=='dur'){const[b,p]=await open();console.log(await p.evaluate(()=>JSON.stringify(TL.map(s=>[s.a,s.d]))));return b.close()}
if(mode=='sheet'){const dir=fs.mkdtempSync('/tmp/sh');const[b,p]=await open();const ts=a3.includes(',')?a3.split(',').map(Number):await p.evaluate(()=>BEATS.flatMap(b=>b.k.map((k,i)=>b.a+Math.min(b.d-.05,((b.k[i+1]??b.d)*.6+k*.4)))));let k=0;for(const t of ts){fs.writeFileSync(`${dir}/${String(k++).padStart(3,0)}.jpg`,Buffer.from(await p.evaluate(t=>shot(t,.85),t),'base64'))}await b.close();const cols=Math.min(+a4||6,ts.length);execSync(`ffmpeg -y -loglevel error -i ${dir}/%03d.jpg -vf "scale=270:-1,tile=${cols}x${Math.ceil(ts.length/cols)}:padding=4" -frames:v 1 ${out}`);return}
const fps=+(a3||60),n=+(a4||4);const[b0,p0]=await open();const D=await p0.evaluate(()=>DUR);await b0.close();const N=Math.round(D*fps);console.log('frames',N);
await Promise.all([...Array(n)].map(async(_,w)=>{const[b,p]=await open();if(process.env.ONLY&&!process.env.ONLY.split(',').includes(''+w))return;const s=Math.floor(N*w/n),e=Math.floor(N*(w+1)/n);
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',fps,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','8','-threads','1',`${out}.${w}.mp4`],{stdio:['pipe','inherit','inherit']});
 for(let i=s;i<e;i++){const d=Buffer.from(await p.evaluate(t=>shot(t,.95),i/fps),'base64');if(!ff.stdin.write(d))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()}));
fs.writeFileSync(out+'.txt',[...Array(n)].map((_,w)=>`file '${path.resolve(out)}.${w}.mp4'`).join('\n'));process.exit(0)})()
