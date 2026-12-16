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
const file=join(root,'output',board?'review.html':'092/player.html');
const media=join(root,'output/092/captioned.mp4');
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const result=join(root,'review/092/edition-d10baa60797bc4c6',mode+'-playback.json');
const sha=digest(media);
assert.equal(sha,'f2ae2a940112ab19088748108b42a26e3c5356de39e0b7863a91279805b86f91');
async function test(){
 const tmp=join(root,'temp');
 const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
   env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(file).href+'',{waitUntil:'domcontentloaded'});
  const video=page.locator(board?'#e092 video':'video');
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
     for(const n of [0, 15, 124, 150, 223, 249, 340, 444, 470, 532, 651, 677, 740, 766, 865, 891, 1033, 1059, 1145, 1267, 1293, 1379, 1405, 1462, 1547, 1573, 1614, 1698, 1724, 1794, 1869, 1895, 1985, 2011, 2116, 2199, 2225, 2301, 2327, 2436, 2462, 2583, 2609, 2689, 2715, 2781, 2807, 2917, 2943, 3031, 3057, 3110, 3181, 3207, 3302, 3424, 3450, 3580, 3606, 3720, 3746, 3817, 3892, 3918, 4014, 4040, 4121, 4214, 4240, 4328, 4354, 4426, 4452, 4535, 4561, 4634, 4660, 4751, 4777, 4822, 4848, 4978, 5004, 5070, 5096, 5171, 5264, 5290, 5372, 5398, 5482, 5508, 5572, 5665, 5691, 5796, 5822, 5964, 5990, 6080, 6106, 6214, 6240, 6343, 6369, 6460, 6486, 6574, 6664, 6690, 6792, 6818, 6909, 6935, 7013, 7039, 7151, 7177, 7269, 7389, 7415, 7501, 7635, 7661, 7765, 7791, 7861, 7887, 7999, 8025, 8076, 8102, 8141]){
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
  assert(Math.abs(data.duration-8201/60)<.05 && data.rate===1 && data.audioBytes>0);
  if(board)assert(data.seen.every(([n,t])=>t>n/60+.1 && t<n/60+1));
  else assert(data.ended && Math.abs(data.elapsed-data.duration)<3 && data.callbacks>0 && data.seen[1]>8201/60-.17 &&
    !data.events.some(([kind])=>['seeking','ratechange'].includes(kind)));
  const log={mode,version:browser.version(),sha,source:digest(file),method:digest(__filename),
    outputMuted:true,humanPlayback:false,...data};
  fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
