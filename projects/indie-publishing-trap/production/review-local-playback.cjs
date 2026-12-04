// Functional playback check of our own local delivery page; not human listening.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const R=path.resolve(__dirname,'../../..'),Q=path.join(__dirname,'local/qa');
const puppeteer=require(path.join(R,'motion-canvas/node_modules/puppeteer'));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
async function main(){
 const d=read(path.join(__dirname,'delivery-output.json'));
 if(!d.directory.includes('critical-v3-delivery'))throw Error('Current revision delivery required');
 const master=d.files.find(f=>f.name==='indie-publishing-trap.captioned.mp4');
 const file=path.join(R,d.directory,master.name);
 if(crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')!==master.sha256)throw Error('Master changed');
 const url='http://127.0.0.1:9331/@fs/'+path.join(R,d.directory,'index.html').replaceAll('\\','/');
 const browser=await puppeteer.launch({headless:true,args:['--disable-gpu','--renderer-process-limit=2'],userDataDir:path.join(__dirname,'local/browser-review-v3')});
 try{
  const page=await browser.newPage();await page.setViewport({width:1365,height:900});await page.goto(url,{waitUntil:'networkidle0'});
  await page.waitForFunction(()=>document.querySelector('video')?.readyState>=2);
  const start=await page.evaluate(async()=>{const v=document.querySelector('video');v.muted=true;v.currentTime=5;await v.play();return v.currentTime});
  await new Promise(r=>setTimeout(r,3500));
  const result=await page.evaluate(()=>{const v=document.querySelector('video');return {playedTo:v.currentTime,error:v.error?.message??null,width:v.videoWidth,height:v.videoHeight,readyState:v.readyState,duration:v.duration,paused:v.paused}});
  if(result.error||result.playedTo<=start+.5||result.width!==1920||result.height!==1080)throw Error(JSON.stringify(result));
  await page.screenshot({path:path.join(Q,'browser-desktop-v3.png')});
  const jobs=read(path.join(__dirname,'local/visual-jobs.json')).jobs;
  const j=jobs.find(j=>j.id==='03c');const seek=2+j.startFrame/60+Math.max(...j.diagram.cueTimes)+1;
  await page.evaluate(t=>{const v=document.querySelector('video');v.pause();v.currentTime=t},seek);
  await page.waitForFunction(t=>{const v=document.querySelector('video');return !v.seeking&&Math.abs(v.currentTime-t)<.1}, {},seek);
  await page.screenshot({path:path.join(Q,'browser-wage-scene-v3.png')});
  await page.setViewport({width:375,height:812});await page.screenshot({path:path.join(Q,'browser-mobile-v3.png')});
  const mobile=await page.evaluate(()=>({viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,videoWidth:document.querySelector('video').getBoundingClientRect().width}));
  if(mobile.scrollWidth>mobile.viewport+1)throw Error(JSON.stringify(mobile));
  fs.writeFileSync(path.join(Q,'critical-browser-review.json'),JSON.stringify({url,masterSha256:master.sha256,playedFrom:start,...result,mobile,method:'Headless Chromium functional playback of local delivery page; actual screenshots inspected separately',humanListening:false},null,2)+'\n');
  console.log(JSON.stringify({url,playedFrom:start,...result,mobile}));
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
