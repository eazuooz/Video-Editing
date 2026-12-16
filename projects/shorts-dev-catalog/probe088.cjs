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
const file=join(root,'output',board?'review.html':'088/player.html');
const media=join(root,'output/088/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/088/edition-cb785256418526fd',mode+'-playback.json');
const sha=digest(media);
assert.equal(sha,'73cc762664e20586da3cb0481f8d47c5ce653d410f8bc5deea7e826872605439');
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'',{waitUntil:'domcontentloaded'});
  const video=page.locator(board?'#e088 video':'video');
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
     for(const n of [0, 52, 154, 180, 271, 375, 401, 478, 559, 585, 630, 707, 733, 786, 895, 921, 988, 1056, 1082, 1142, 1168, 1216, 1324, 1350, 1412, 1502, 1528, 1599, 1694, 1720, 1768, 1868, 1894, 1969, 2052, 2078, 2232, 2258, 2315, 2429, 2455, 2512, 2538, 2645, 2671, 2709, 2799, 2825, 2894, 2920, 3062, 3088, 3151, 3264, 3290, 3355, 3438, 3464, 3527, 3633, 3659, 3734, 3809, 3835, 3878, 3975, 4001, 4119, 4145, 4207, 4297, 4323, 4420, 4446, 4524, 4550, 4626, 4778, 4804, 4873, 4980, 5006, 5055, 5081, 5172, 5276, 5302, 5387, 5413, 5485, 5511, 5565, 5650, 5676, 5728, 5800, 5826, 5886, 5912, 5969, 6089, 6115, 6189, 6276, 6302, 6432, 6458, 6581, 6607, 6669, 6785, 6811, 6864, 6946, 6972, 7043, 7151, 7177, 7235, 7307, 7333, 7448, 7474, 7556, 7632, 7658, 7788, 7814, 7890, 7992, 8018, 8065, 8155]){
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
  assert(Math.abs(data.duration-8215/60)<.05 && data.rate===1 && data.audioBytes>0);
  if(board)assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  else assert(data.ended && Math.abs(data.elapsed-data.duration)<3 && data.callbacks>0 && data.seen[1]>8215/60-.17 &&
    !data.events.some(([kind])=>['seeking','ratechange'].includes(kind)));
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
