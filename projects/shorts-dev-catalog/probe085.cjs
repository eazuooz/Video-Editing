// Exercise the delivered local player without any user profile or external requests.
// Install playwright-core@1.55.0 under the version's work/qa-browser directory.
const fs = require('node:fs');
const {join,resolve}=require('node:path');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const [root,mode]=process.argv.slice(2);
assert.equal(resolve(root).replaceAll('\\','/').toLowerCase(),'d:/yamyamproduction/shorts-dev-catalog/v1');
assert(['player','board'].includes(mode));
const {chromium}=require(join(root,'work/qa-browser/node_modules/playwright-core'));
const board=mode==='board';
const file=join(root,'output',board?'review.html':'085/player.html');
const media=join(root,'output/085/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/085/edition-7ef50011a418f6ee',mode+'-playback.json');
const sha=digest(media);
assert.equal(sha,'31e2727cdadf228cf57f654f8a6d3d3cf99ac68b43ad8f9f7638edc28819bd05');
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'',{waitUntil:'domcontentloaded'});
  const video=page.locator(board?'#e085 video':'video');
  assert.equal(await video.count(),1);
  await page.waitForTimeout(1200);
  await video.scrollIntoViewIfNeeded();
  assert(await video.isVisible());
  const data=await video.evaluate(async (v,board)=>{
   const events=[];
   const duration=board?65000:245000;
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
    if(board){
     for(const n of [0, 130, 156, 232, 431, 457, 585, 685, 711, 841, 867, 1041, 1151, 1177, 1249, 1317, 1343, 1485, 1511, 1641, 1667, 1722, 1890, 1916, 2047, 2073, 2334, 2360, 2429, 2503, 2529, 2805, 2831, 2996, 3020, 3177, 3203, 3284, 3402, 3428, 3575, 3601, 3755, 3781, 3981, 4007, 4169, 4306, 4353, 4464, 4536, 4617, 4643, 4735, 4820, 4891, 5021, 5140, 5283, 5309, 5409, 5506, 5719, 5745, 5820, 5896, 5966, 5992, 6039, 6157, 6335, 6361, 6412, 6511, 6537, 6655, 6681, 6759, 6842, 6868, 6932, 7024, 7050, 7254, 7355, 7381, 7499, 7525, 7802, 7828, 7881, 7998, 8024, 8110, 8196, 8222, 8274, 8467]){
      if(n){const done=at('seeked');v.currentTime=n/60;await done}
      await v.play();await new Promise(done=>setTimeout(done,340));v.pause();
      seen.push([n,v.currentTime]);
     }
    }else{
     const watch=()=>{if(!v.ended){seen.push(v.currentTime);v.requestVideoFrameCallback(watch)}};
     const done=at('ended');v.requestVideoFrameCallback(watch);await v.play();await done;
    }
    return {elapsed:(performance.now()-start)/1000,src:v.currentSrc,dimensions:[v.videoWidth,v.videoHeight],
     duration:v.duration,rate:v.playbackRate,ended:v.ended,events,seen:board?seen:[seen[0],seen.at(-1)],callbacks:seen.length,
     audioBytes:v.webkitAudioDecodedByteCount,videoBytes:v.webkitVideoDecodedByteCount,
     decoded:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames};
   };
   return await Promise.race([open(),monitor])
  },board);
  console.log(JSON.stringify(data).slice(0,1100));
  assert.equal(data.src,pathToFileURL(media).href);
  assert.deepEqual(data.dimensions,[1080,1920]);
  assert(Math.abs(data.duration-8527/60)<.05 && data.rate===1 && data.audioBytes>0);
  if(board)assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  else assert(data.ended && Math.abs(data.elapsed-data.duration)<3 && data.callbacks>0 && data.seen[1]>8527/60-.17 &&
    !data.events.some(([kind])=>['seeking','ratechange'].includes(kind)));
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
