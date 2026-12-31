// node render.js <spec.json> <outdir> [preview]
// spec: {lines:[...], durs:[...]}  -> outdir/scene_<i>.mp4 (or preview jpgs)
const {chromium}=require(process.env.PW_LIB||'/home/claude/iqora/tests/lib_pw.js');
const {spawn}=require('child_process');const fs=require('fs');const path=require('path');
const [spec,out,mode]=process.argv.slice(2);const S=JSON.parse(fs.readFileSync(spec,'utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(__dirname,'reel.html'));await p.waitForTimeout(400);
await p.evaluate(l=>window.setup(l),S.lines);
let G0=0;
for(let s=0;s<S.durs.length;s++){const dur=S.durs[s];
 if(mode==='preview'){for(const f of [.45,.75]){const t=dur*f;await p.evaluate(a=>window.R(...a),[s,t,dur,G0+t]);await p.screenshot({path:`${out}/pv_${s+1}_${f}.jpg`,type:'jpeg',quality:80});}G0+=dur;continue;}
 const N=Math.round(dur*30);const tmp=`${out}/scene_${s+1}.tmp.mp4`;
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30',tmp]);
 for(let f=0;f<N;f++){const t=f/30;await p.evaluate(a=>window.R(...a),[s,t,dur,G0+t]);const buf=await p.screenshot({type:'jpeg',quality:92});
  if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
 ff.stdin.end();const code=await new Promise(r=>ff.on('close',r));if(code!==0)throw new Error('ffmpeg '+code);
 fs.renameSync(tmp,`${out}/scene_${s+1}.mp4`);console.log('scene',s+1,N);G0+=dur;}
await b.close();})();
