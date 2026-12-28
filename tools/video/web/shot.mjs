import puppeteer from 'puppeteer-core';import {spawn} from 'child_process';import fs from 'fs';
const [,,mode,...a]=process.argv;
const b=await puppeteer.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files','--hide-scrollbars','--force-color-profile=srgb'],protocolTimeout:600000,defaultViewport:{width:1920,height:1080}});
const p=await b.newPage();p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('page:',t)});p.on('pageerror',e=>console.log('ERR',e.message));
const c0=await p.createCDPSession();
await p.goto('http://127.0.0.1:8123/index.html'+(process.env.Q||''));await p.waitForFunction('window.ready===true',{timeout:120000});
const grab=async(k,t)=>{await p.evaluate((k,t)=>{window.draw(k,t)},k,t);const r=await c0.send('Page.captureScreenshot',{format:'jpeg',quality:92,optimizeForSpeed:true});return Buffer.from(r.data,'base64')};
if(mode=='stills'){for(const s of a){const[k,t]=s.split('@');const T=Date.now();const f=await grab(k,+t);console.log(s,Date.now()-T,'ms');fs.writeFileSync(`../st_${k}_${t}.jpg`,f)}}
else{const N=await p.evaluate('window.scenes');for(const k of a){const out=`../out/${k}.mp4`;if(fs.existsSync(out))continue;const tmp=`../out/${k}.part.mp4`;const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-r','30','-threads','1',tmp],{stdio:['pipe','inherit','inherit']});const T=Date.now();
 for(let i=0;i<N[k];i++){const f=await grab(k,i/30);if(!ff.stdin.write(f))await new Promise(r=>ff.stdin.once('drain',r));if(i%60==0)console.log(k,i,'/',N[k],((Date.now()-T)/(i+1)).toFixed(0),'ms/f')}ff.stdin.end();const code=await new Promise(r=>ff.on('close',r));if(code===0)fs.renameSync(tmp,out);console.log(k,'done',code)}}
await b.close();
