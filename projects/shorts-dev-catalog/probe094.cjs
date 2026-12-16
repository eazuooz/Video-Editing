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
const file=join(root,'output',board?'review.html':'094/player.html');
const media=join(root,'output/094/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/094/edition-cde22b035b3552a6',mode+'-playback.json');
const sha=digest(media);
assert.equal(sha,'957f6be6ff016790927551645425ea96ba6611a8a2a3763dd628c754ead010d9');
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'',{waitUntil:'domcontentloaded'});
  const video=page.locator(board?'#e094 video':'video');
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
     for(const n of [0, 84, 108, 134, 197, 326, 352, 404, 516, 542, 602, 628, 722, 748, 853, 962, 988, 1055, 1136, 1162, 1226, 1252, 1357, 1447, 1473, 1557, 1583, 1659, 1753, 1779, 1852, 1878, 1930, 2002, 2028, 2092, 2118, 2204, 2230, 2328, 2354, 2438, 2537, 2563, 2643, 2669, 2738, 2764, 2864, 2890, 2998, 3024, 3067, 3195, 3221, 3287, 3313, 3358, 3384, 3506, 3532, 3653, 3679, 3741, 3767, 3817, 3843, 3918, 3944, 4032, 4058, 4110, 4227, 4253, 4365, 4391, 4493, 4519, 4576, 4690, 4716, 4779, 4805, 4901, 4970, 4996, 5075, 5101, 5157, 5275, 5301, 5394, 5420, 5476, 5502, 5583, 5609, 5741, 5767, 5901, 5927, 5999, 6025, 6116, 6235, 6261, 6332, 6441, 6467, 6601, 6627, 6736, 6762, 6839]){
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
  assert(Math.abs(data.duration-6899/60)<.05 && data.rate===1 && data.audioBytes>0);
  if(board)assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  else assert(data.ended && Math.abs(data.elapsed-data.duration)<3 && data.callbacks>0 && data.seen[1]>6899/60-.17 &&
    !data.events.some(([kind])=>['seeking','ratechange'].includes(kind)));
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
