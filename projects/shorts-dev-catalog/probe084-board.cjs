// Exercise the delivered local player without any user profile or external requests.
// Install playwright-core@1.55.0 under the version's work/qa-browser directory.
const fs = require('node:fs');
const {join,resolve}=require('node:path');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const [root,mode]=process.argv.slice(2);
assert.equal(resolve(root).replaceAll('\\','/').toLowerCase(),'d:/yamyamproduction/shorts-dev-catalog/v1');
assert.equal(mode,'board');
const {chromium}=require(join(root,'work/qa-browser/node_modules/playwright-core'));
const board=mode==='board';
const file=join(root,'output',board?'review.html':'084/player.html');
const media=join(root,'output/084/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/084/edition-9735638314bcdc2c',mode+'-'+digest(file).slice(0,16)+'-playback.json');
const sha=digest(media);
assert.equal(sha,'abe86d78e0273f7aafd5fde73abe70ea5847f608e90352707f68b847e917c44a');
const positions=[0, 6, 118, 144, 250, 381, 407, 656, 682, 718, 887, 913, 1031, 1057, 1250, 1276, 1416, 1539, 1565, 1724, 1840, 1914, 2021, 2107, 2177, 2274, 2365, 2557, 2600, 2689, 2715, 2758, 2921, 2947, 3091, 3243, 3269, 3455, 3481, 3541, 3665, 3767, 3904, 3930, 4026, 4197, 4273, 4413, 4582, 4608, 4783, 4809, 4904, 5007, 5194, 5220, 5364, 5546, 5572, 5780, 5806, 5982, 6008, 6144, 6255, 6360, 6446, 6472, 6705, 6776, 6888, 6978, 7004, 7056, 7292, 7446, 7551, 7577, 7711, 7737, 7903, 7929, 8040, 8066, 8135, 8220, 8246, 8330, 8436];
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'#e084',{waitUntil:'load'});
  const video=page.locator(board?'#e084 video':'video');
  assert.equal(await video.count(),1);
  await page.waitForTimeout(1200);
  await video.scrollIntoViewIfNeeded();
  assert(await video.isVisible());
  const data=await video.evaluate(async (v,positions)=>{
   const events=[];
   const duration=65000;
   let start=performance.now();
   const monitor=new Promise((_,bad)=>{
    setTimeout(()=>bad(Error('play timeout')),duration);
    v.addEventListener('error',()=>bad(Error(v.error?.message||'play failed')));
   });
   const open=async()=>{
    for(const kind of ['playing','waiting','stalled','ended','pause','seeking','ratechange'])
      v.addEventListener(kind,()=>events.push([kind,v.currentTime]));
    const at=key=>new Promise(done=>v.addEventListener(key,done,{once:true}));
    if(!v.readyState){const ready=at('loadedmetadata');v.load();await ready}
    const seen=[];
    start=performance.now();
    {
     for(const n of positions){
      if(n){const done=at('seeked');v.currentTime=n/60;await done}
      // Decode can take longer than 340 ms on a cold board. Check presented frames.
      const wall=performance.now();
      await v.play();
      let count=0, pts=-1;
      do {
       const frame=await new Promise(ok=>v.requestVideoFrameCallback((_,meta)=>ok(meta)));
       if (frame.mediaTime>=n/60-.02 && frame.mediaTime>pts) {count++;pts=frame.mediaTime}
       if(performance.now()-wall>4500)throw Error('no steady playback at frame '+n);
      } while(count<8 || pts<n/60+.25 || v.currentTime<n/60+.25);
      events.push(['shown',n,count,pts,performance.now()-wall]);
      v.pause();
      seen.push([n,v.currentTime]);
     }
    }
    return {elapsed:(performance.now()-start)/1000,src:v.currentSrc,dimensions:[v.videoWidth,v.videoHeight],
     duration:v.duration,rate:v.playbackRate,ended:v.ended,events,seen,callbacks:seen.length,
     audioBytes:v.webkitAudioDecodedByteCount,videoBytes:v.webkitVideoDecodedByteCount,
     decoded:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames};
   };
   return await Promise.race([open(),monitor])
  },positions);
  console.log(JSON.stringify(data).slice(0,1100));
  assert.equal(data.src,pathToFileURL(media).href);
  assert.deepEqual(data.dimensions,[1080,1920]);
  assert(Math.abs(data.duration-8496/60)<.05 && data.rate===1 && data.audioBytes>0);
  assert.deepEqual(data.seen.map(([n])=>n),positions);
  assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  assert.equal(data.events.filter(([type])=>type==='shown').length,positions.length);
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
