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
const file=join(root,'output',board?'review.html':'087/player.html');
const media=join(root,'output/087/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/087/edition-f4206c02e9dc6df6',mode+'-'+digest(file).slice(0,16)+'-playback.json');
const sha=digest(media);
assert.equal(sha,'710369968c32191a6bbf0add8101300bdc817bf50f11f6a63318eab0f10793cb');
const positions=[0, 60, 154, 180, 228, 326, 352, 414, 526, 552, 606, 708, 817, 843, 908, 983, 1009, 1163, 1189, 1241, 1316, 1342, 1410, 1484, 1510, 1557, 1649, 1675, 1731, 1840, 1944, 1970, 2053, 2151, 2298, 2324, 2395, 2504, 2530, 2582, 2648, 2674, 2769, 2868, 2894, 2981, 3042, 3068, 3158, 3184, 3326, 3352, 3440, 3515, 3541, 3613, 3713, 3739, 3798, 3878, 3904, 3985, 4062, 4156, 4182, 4244, 4329, 4355, 4436, 4462, 4580, 4606, 4658, 4753, 4779, 4855, 5011, 5037, 5090, 5166, 5192, 5287, 5366, 5452, 5478, 5608, 5634, 5691, 5829, 5855, 5922, 6039, 6065, 6133, 6189, 6215, 6292, 6400, 6426, 6506, 6625, 6651, 6704, 6758, 6845, 6871, 6971, 7079, 7105, 7157, 7256, 7282, 7347, 7477, 7503, 7565, 7655, 7681, 7811, 7837, 7900, 8026, 8104, 8130, 8204, 8300, 8326, 8383, 8453];
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'#e087',{waitUntil:'load'});
  const video=page.locator(board?'#e087 video':'video');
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
  assert(Math.abs(data.duration-8513/60)<.05 && data.rate===1 && data.audioBytes>0);
  assert.deepEqual(data.seen.map(([n])=>n),positions);
  assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  assert.equal(data.events.filter(([type])=>type==='shown').length,positions.length);
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
