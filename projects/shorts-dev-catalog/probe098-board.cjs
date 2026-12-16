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
const file=join(root,'output',board?'review.html':'098/player.html');
const media=join(root,'output/098/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/098/edition-2a208004d094fadf',mode+'-'+digest(file).slice(0,16)+'-playback.json');
const sha=digest(media);
assert.equal(sha,'a25c0d1740998bff52622bebe996aaf84de4deb8048e88401830563f7cbec898');
const positions=[0, 96, 192, 236, 280, 358, 376, 437, 476, 515, 572, 629, 677, 726, 767, 808, 880, 892, 953, 1049, 1145, 1191, 1238, 1302, 1305, 1366, 1412, 1459, 1499, 1539, 1578, 1617, 1697, 1717, 1778, 1812, 1846, 1885, 1924, 1986, 1988, 2049, 2099, 2150, 2194, 2238, 2328, 2341, 2383, 2444, 2540, 2636, 2680, 2725, 2770, 2815, 2876, 2938, 2972, 3007, 3056, 3106, 3159, 3213, 3327, 3381, 3442, 3493, 3544, 3591, 3639, 3728, 3756, 3817, 3873, 3929, 3985, 4041, 4075, 4110, 4160, 4210, 4259, 4308, 4372, 4437, 4533, 4629, 4672, 4715, 4760, 4805, 4860, 4915, 4960, 5005, 5058, 5111, 5155, 5199, 5240, 5282, 5317, 5353, 5461, 5509, 5570, 5619, 5668, 5764, 5860, 5898, 5937, 5972, 6008, 6095, 6122, 6183, 6237, 6291, 6328, 6366, 6422, 6478, 6568, 6598, 6659, 6755, 6851, 6897, 6944, 7010, 7016, 7077, 7154, 7171, 7232, 7310, 7327, 7388, 7459, 7470, 7531, 7572, 7614, 7660, 7707, 7778, 7788, 7849, 7890, 7932, 7993, 8055, 8150, 8160, 8205, 8230];
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'#e098',{waitUntil:'load'});
  const video=page.locator(board?'#e098 video':'video');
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
  assert(Math.abs(data.duration-8266/60)<.05 && data.rate===1 && data.audioBytes>0);
  assert.deepEqual(data.seen.map(([n])=>n),positions);
  assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  assert.equal(data.events.filter(([type])=>type==='shown').length,positions.length);
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
