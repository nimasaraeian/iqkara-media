const {chromium}=require('/home/claude/iqora/tests/lib_pw.js');
const [,,from,to,dir]=process.argv;
(async()=>{const b=await chromium.launch({args:['--no-sandbox']});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/reel.html');await p.waitForTimeout(400);
require('fs').mkdirSync(dir,{recursive:true});let i=0;
for(let f=Math.round(from*30);f<Math.round(to*30);f++){await p.evaluate(t=>render(t),f/30);await p.screenshot({path:`${dir}/${String(i++).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}
await b.close();})();
