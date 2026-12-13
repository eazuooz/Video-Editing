// Confirm the first five seconds after canplaythrough without any user profile or external requests.
// Install playwright-core@1.55.0 under the version's work/qa-browser directory.
const fs = require('node:fs');
const {join,resolve}=require('node:path');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const [root,mode]=process.argv.slice(2);
assert.equal(resolve(root).replaceAll('\\','/').toLowerCase(),'d:/yamyamproduction/shorts-dev-catalog/v1');
assert.equal(mode,'startup');
const {chromium}=require(join(root,'work/qa-browser/node_modules/playwright-core'));

const file=join(root,'output','review.html');
const media=join(root,'output/039/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/039/edition-603a6b94816fb481',mode+'-'+digest(file).slice(0,16)+'-playback.json');
const sha=digest(media);
assert.equal(sha,'d69598380973bd190f2754634353cf4632a295e230a0bf07ca386e66f632c380');
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:1366,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'#e039',{waitUntil:'load'});
  const video=page.locator('#e039 video');
  assert.equal(await video.count(),1);
  await page.waitForTimeout(1200);
  await video.scrollIntoViewIfNeeded();
  assert(await video.isVisible());
  const data=await video.evaluate(async (v)=>{
   const events=[];
   const duration=25000;
   let start=performance.now();
   const monitor=new Promise((_,bad)=>{
    setTimeout(()=>bad(Error('play timeout')),duration);
    v.addEventListener('error',()=>bad(Error(v.error?.message||'play failed')));
   });
   const open=async()=>{
    for(const kind of ['playing','waiting','stalled','ended','pause','seeking','ratechange'])
      v.addEventListener(kind,()=>events.push([kind,v.currentTime]));
    const at=key=>new Promise(done=>v.addEventListener(key,done,{once:true}));
    v.preload='auto'; if(v.readyState<4){const ready=at('canplaythrough');v.load();await ready}
    const seen=[],drops=[];
    let lastDrop = 0;
    start=performance.now();
     const watch=()=>{if(!v.ended){const missed=v.getVideoPlaybackQuality().droppedVideoFrames;
       if (missed>lastDrop) {drops.push([v.currentTime,missed-lastDrop]);lastDrop=missed}
       seen.push(v.currentTime);v.requestVideoFrameCallback(watch)}};
     v.requestVideoFrameCallback(watch);await v.play();while(v.currentTime<5)await at('timeupdate');v.pause();
    return {elapsed:(performance.now()-start)/1000,src:v.currentSrc,dimensions:[v.videoWidth,v.videoHeight],
     duration:v.duration,rate:v.playbackRate,ended:v.ended,events,drops,seen:[seen[0],seen.at(-1)],callbacks:seen.length,
     audioBytes:v.webkitAudioDecodedByteCount,videoBytes:v.webkitVideoDecodedByteCount,
     decoded:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames};
   };
   return await Promise.race([open(),monitor])
  });
  console.log(JSON.stringify(data).slice(0,1100));
  assert.equal(data.src,pathToFileURL(media).href);
  assert.deepEqual(data.dimensions,[1080,1920]);
  assert(Math.abs(data.duration-5616/60)<.05 && data.rate===1 && data.audioBytes>0);
  assert(!data.ended && data.elapsed<8 && data.callbacks>275 && data.seen[1]>=4.9 &&
    !data.events.some(([kind])=>['seeking','ratechange'].includes(kind)));
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
