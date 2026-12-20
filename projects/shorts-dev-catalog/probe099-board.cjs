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
const file=join(root,'output',board?'review.html':'099/player.html');
const media=join(root,'output/099/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/099/edition-692713fd39572c9b',mode+'-'+digest(file).slice(0,16)+'-playback.json');
const sha=digest(media);
assert.equal(sha,'60d0791d4c02053f454cc7943ae4b59593269b2d64e43c8b3613716726e36a47');
const positions=[0, 24, 48, 72, 96, 108, 120, 144, 168, 192, 215, 216, 255, 293, 294, 349, 403, 404, 468, 531, 532, 596, 660, 661, 672, 696, 720, 744, 768, 769, 792, 816, 840, 853, 864, 876, 877, 918, 959, 960, 1005, 1049, 1050, 1112, 1174, 1175, 1229, 1283, 1284, 1340, 1395, 1396, 1452, 1507, 1508, 1558, 1607, 1608, 1642, 1676, 1677, 1727, 1776, 1777, 1821, 1865, 1866, 1936, 2005, 2006, 2057, 2107, 2108, 2155, 2202, 2203, 2251, 2299, 2300, 2362, 2423, 2424, 2448, 2472, 2496, 2520, 2524, 2526, 2532, 2544, 2568, 2592, 2616, 2639, 2640, 2721, 2801, 2802, 2853, 2903, 2904, 2950, 2996, 2997, 3056, 3115, 3116, 3156, 3195, 3196, 3243, 3290, 3291, 3341, 3391, 3392, 3457, 3521, 3522, 3575, 3627, 3628, 3691, 3754, 3755, 3813, 3871, 3872, 3947, 4022, 4023, 4072, 4121, 4122, 4173, 4224, 4225, 4296, 4367, 4368, 4419, 4469, 4470, 4515, 4560, 4561, 4612, 4662, 4663, 4732, 4800, 4801, 4861, 4921, 4922, 4967, 5011, 5012, 5016, 5040, 5064, 5088, 5112, 5120, 5136, 5160, 5180, 5182, 5184, 5208, 5216, 5218, 5227, 5228, 5281, 5333, 5334, 5373, 5411, 5412, 5471, 5530, 5531, 5588, 5645, 5646, 5696, 5745, 5746, 5787, 5828, 5829, 5889, 5948, 5949, 6056, 6163, 6164, 6201, 6238, 6239, 6297, 6355, 6356, 6425, 6493, 6494, 6571, 6647, 6648, 6717, 6785, 6786, 6840, 6893, 6894, 6912, 6936, 6960, 6984, 7002, 7008, 7032, 7056, 7080, 7104, 7109, 7110, 7188, 7266, 7267, 7320, 7373, 7374, 7422, 7469, 7470, 7515, 7560, 7561, 7604, 7646, 7647, 7717, 7787, 7788, 7838, 7888, 7889, 7964, 8038, 8039, 8091, 8142, 8143, 8190, 8237, 8238, 8285, 8331, 8332, 8400, 8467, 8468, 8532, 8595, 8596, 8648, 8699, 8700, 8771, 8842, 8843, 8919, 8994, 8995, 9056, 9117];
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'#e099',{waitUntil:'load'});
  const video=page.locator(board?'#e099 video':'video');
  assert.equal(await video.count(),1);
  await page.waitForTimeout(1200);
  await video.scrollIntoViewIfNeeded();
  assert(await video.isVisible());
  const data=await video.evaluate(async (v,positions)=>{
   const events=[];
   const duration=240000;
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
      // Start the last probe far enough back to check motion and the final frame.
      const target = Math.min(n,9118-36);
      if(n){const done=at('seeked');v.currentTime=target/60;await done}
      // Decode can take longer than 340 ms on a cold board. Check presented frames.
      const wall=performance.now();
      await v.play();
      let count=0, pts=-1;
      do {
       const frame=await new Promise(ok=>v.requestVideoFrameCallback((_,meta)=>ok(meta)));
       if (frame.mediaTime>=target/60-.02 && frame.mediaTime>pts) {count++;pts=frame.mediaTime}
       if(performance.now()-wall>4500)throw Error('no steady playback at frame '+n);
      } while(count<8 || pts<target/60+.25 || v.currentTime<target/60+.25);
      if (target !== n) {
       const ended=at('ended');
       while (pts < n/60-.003) {
        const frame=await new Promise(ok=>v.requestVideoFrameCallback((_,meta)=>ok(meta)));
        pts=frame.mediaTime;
       }
       if (!v.ended) await ended;
       if (Math.abs(pts-n/60)>.003 || !v.ended) throw Error('last frame missing');
      }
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
  assert(Math.abs(data.duration-9118/60)<.05 && data.rate===1 && data.audioBytes>0);
  assert.deepEqual(data.seen.map(([n])=>n),positions);
  assert(data.seen.every(([n,t])=>n===9117 ? Math.abs(t-9118/60)<.001 : t>n/60+.1 && t<n/60+1));
  assert.equal(data.events.filter(([type])=>type==='shown').length,positions.length);
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
