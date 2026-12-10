/** Check this task's local delivery in an isolated headless browser. */
const fs=require('fs'),path=require('path');
const puppeteer=require('D:/Github/VideoEditing/motion-canvas/node_modules/puppeteer');
const W='D:/YamyamProduction/reference-video-20261210/analysis-v1';
const P=path.resolve(__dirname,'..');
const base='http://127.0.0.1:9347/';
const target=path.join(W,'review-check');fs.mkdirSync(target,{recursive:true});
(async()=>{
 const checks=[];
 for(const file of ['','script.html','correspondence.html','rules.html','sources.json','shader-journey.ko.srt','shader-journey.en.srt']){
  const r=await fetch(base+file);const body=await r.text();if(!r.ok||body.length<100)throw new Error('HTTP '+file);
  checks.push({file,status:r.status,bytes:Buffer.byteLength(body)});
 }
 for(const file of ['shader-journey.clean.mp4','shader-journey.captioned.mp4']){
  const r=await fetch(base+file,{headers:{Range:'bytes=0-1023'}});const data=await r.arrayBuffer();
  if(r.status!==206||data.byteLength!==1024)throw new Error('Range '+file);
  checks.push({file,status:r.status,contentRange:r.headers.get('content-range'),bytes:data.byteLength});
 }
 const browser=await puppeteer.launch({headless:true,args:['--disable-gpu','--autoplay-policy=no-user-gesture-required']});
 const results=[];
 try{
  for(const viewport of [{width:1280,height:900},{width:390,height:844}]){
   const page=await browser.newPage();await page.setViewport(viewport);const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base,{waitUntil:'networkidle2'});await page.waitForFunction(()=>document.querySelector('video').readyState>=1);
   const initial=await page.evaluate(()=>({duration:document.querySelector('video').duration,width:document.documentElement.scrollWidth,viewport:window.innerWidth,wiki:!!document.querySelector('a[href*="4320b1ff"]')}));
   if(Math.abs(initial.duration-601.2833333333)>.1||initial.width>initial.viewport||!initial.wiki)throw new Error('layout or metadata '+JSON.stringify(initial));
   await page.evaluate(async()=>{const v=document.querySelector('video');v.muted=true;v.currentTime=150;await new Promise(r=>v.addEventListener('seeked',r,{once:true}));await v.play();});
   await page.waitForFunction(()=>document.querySelector('video').currentTime>151);
   const playback=await page.evaluate(()=>{const v=document.querySelector('video');v.pause();return{currentTime:v.currentTime,error:v.error&&v.error.message,decodedFrames:v.getVideoPlaybackQuality().totalVideoFrames};});
   if(playback.error||playback.decodedFrames<1||errors.length)throw new Error('playback '+JSON.stringify({playback,errors}));
   const screenshot=path.join(target,'review-'+viewport.width+'.png');await page.screenshot({path:screenshot,fullPage:true});
   results.push({viewport,initial,playback,errors,screenshot});await page.close();
  }
 }finally{await browser.close();}
 const result={checkedAt:new Date().toISOString(),base,http:checks,browser:results,passed:true,humanListening:false};
 fs.writeFileSync(path.join(P,'planning','review-web-qa.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
})().catch(e=>{console.error(e);process.exitCode=1;});
