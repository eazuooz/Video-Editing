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
const file=join(root,'output',board?'review.html':'089/player.html');
const media=join(root,'output/089/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/089/edition-6de6b8f240529207',mode+'-'+digest(file).slice(0,16)+'-playback.json');
const sha=digest(media);
assert.equal(sha,'fa9788b7c8c4347a1c4fbb582934c940a96792d70d51029c236f46a86cd5a7d5');
const positions=[0, 96, 154, 180, 282, 308, 395, 519, 545, 612, 638, 690, 794, 820, 911, 1007, 1033, 1124, 1150, 1213, 1294, 1320, 1379, 1405, 1472, 1498, 1652, 1678, 1726, 1812, 1838, 1905, 2048, 2074, 2145, 2235, 2261, 2314, 2395, 2421, 2492, 2630, 2656, 2729, 2755, 2835, 2861, 2932, 3051, 3077, 3125, 3233, 3259, 3323, 3349, 3491, 3517, 3585, 3680, 3706, 3768, 3908, 3934, 4021, 4122, 4148, 4197, 4223, 4322, 4348, 4402, 4470, 4496, 4574, 4666, 4692, 4754, 4859, 4885, 4938, 5047, 5073, 5151, 5177, 5234, 5324, 5350, 5412, 5507, 5533, 5646, 5779, 5805, 5923, 5949, 6030, 6119, 6145, 6236, 6347, 6373, 6452, 6478, 6533, 6559, 6647, 6673, 6803, 6829, 6908, 6934, 7050, 7076, 7145, 7171, 7249, 7275, 7377, 7403, 7455, 7575, 7601, 7695, 7721, 7809, 7835, 7919, 7999, 8025, 8111, 8137, 8201, 8227, 8302, 8328, 8425, 8451, 8495];
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'#e089',{waitUntil:'load'});
  const video=page.locator(board?'#e089 video':'video');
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
  assert(Math.abs(data.duration-8555/60)<.05 && data.rate===1 && data.audioBytes>0);
  assert.deepEqual(data.seen.map(([n])=>n),positions);
  assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  assert.equal(data.events.filter(([type])=>type==='shown').length,positions.length);
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
