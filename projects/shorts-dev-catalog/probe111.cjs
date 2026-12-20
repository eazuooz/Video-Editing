// Check the 111 concertina cut in its dedicated QA directory using the catalog playback tests.
const fs = require('node:fs');
const {join, resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const [root, mode, id, key, pin] = process.argv.slice(2);
assert.equal(resolve(root).replaceAll('\\','/').toLowerCase(), 'd:/yamyamproduction/shorts-dev-catalog/v1');
assert.equal(id,'111');
assert.equal(key,'c43c6b59b77797b14f8b');
assert(![101,102,104,105,107,108,109].includes(Number(id)));
assert(['player','board','continuous'].includes(mode) && /^[0-9a-f]{20}$/.test(key));
const read = path => JSON.parse(fs.readFileSync(path, 'utf8'));
const digest = path => crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex');
const qa=join(root,'review',id,'edition-'+key);
const validation=join(qa,'decoded.json');
assert.equal(digest(validation), pin);
const board=mode!=='player';
const file=join(root,'output',board?'review.html':id+'/player.html');
const media=join(root,'output',id,'captioned.mp4');
const sha=read(validation).files['captioned.mp4'];
const source=digest(file);
const result=join(qa,mode+(board?'-'+source.slice(0,16):'')+'-playback.json');
const spans=read(join(qa,'subtitles.json'));
const {frames}=read(join(qa,'encoded.json'));
assert.equal(frames,5420);
assert.equal(spans.length,44);
assert.equal(spans.at(-1).end,frames);
assert.equal(digest(media),sha);
assert(!fs.existsSync(result));
const positions=new Set();
for (const [i,c] of spans.entries()) {
  assert.equal(c.id,i+1);
  assert.equal(c.start,i ? spans[i-1].end : 0);
  assert(c.start<c.end);
  for (const f of [c.start,Math.floor((c.start+c.end)/2),c.end-1])
    if (f<=frames-45) positions.add(f);
}
positions.add(frames-1);
const {chromium}=require(join(root,'work/qa-browser/node_modules/playwright-core'));
async function run(){
  const tmp=join(root,'temp');
  const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
    env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
  try{
    const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
    await page.route(/^https?:/,route=>route.abort());
    await page.goto(pathToFileURL(file).href+'#e'+id,{waitUntil:'load'});
    const video=page.locator(board?'#e'+id+' video':'video');
    assert.equal(await video.count(),1);
    await video.scrollIntoViewIfNeeded();
    assert(await video.isVisible());
    const data=await video.evaluate(async (v,{positions,total})=>{
      const at=event=>new Promise(done=>v.addEventListener(event,done,{once:true}));
      const events=[], seen=[], drops=[];
      const fault=new Promise((_,reject)=>{
        setTimeout(()=>reject(Error('No end of playback')), 255000);
        v.addEventListener('error',()=>reject(Error(v.error?.message||'Media error')));
      });
      const test=async()=>{
        for(const kind of ['playing','waiting','stalled','ended','pause','seeking','ratechange'])
          v.addEventListener(kind,()=>events.push([kind,v.currentTime]));
        if(!v.readyState){const ready=at('loadedmetadata');v.load();await ready}
        const start=performance.now();
        if(positions.length){
          for(const frame of positions){
            const target=Math.min(frame,total-45);
            if(frame){const arrived=at('seeked');v.currentTime=target/60;await arrived}
            let count=0,last=-1;
            const wall=performance.now();
            const lastFrame=frame===total-1;
            const end=lastFrame?at('ended'):null;
            await v.play();
            do{
              const sample=await new Promise(done=>v.requestVideoFrameCallback((_,info)=>done(info)));
              if(sample.mediaTime>=target/60-.02 && sample.mediaTime>last){ count++;last=sample.mediaTime; }
              if(performance.now()-wall>5000) throw Error('No motion '+frame);
            }while(count<8 || last<target/60+.25 || (lastFrame && last<frame/60-.003));
            if(lastFrame){
              await end;
              if(Math.abs(last-frame/60)>.003 || !v.ended) throw Error('Final frame not shown');
            }
            events.push(['shown',frame,count,last,performance.now()-wall]);
            v.pause(); seen.push([frame,v.currentTime]);
          }
        }else{
          let previous=0;
          const watch=(_,sample)=>{
            const missed=v.getVideoPlaybackQuality().droppedVideoFrames;
            if(missed>previous){drops.push([v.currentTime,missed-previous]);previous=missed}
            seen.push(sample.mediaTime);
            if(!v.ended)v.requestVideoFrameCallback(watch);
          };
          const done=at('ended');v.requestVideoFrameCallback(watch);await v.play();await done;
        }
        const info=v.getVideoPlaybackQuality();
        return {elapsed:(performance.now()-start)/1000,src:v.currentSrc,dimensions:[v.videoWidth,v.videoHeight],
          duration:v.duration,rate:v.playbackRate,ended:v.ended,events,drops,
          seen:positions.length?seen:[seen[0],seen.at(-1)],callbacks:seen.length,
          audioBytes:v.webkitAudioDecodedByteCount,videoBytes:v.webkitVideoDecodedByteCount,
          decoded:info.totalVideoFrames,dropped:info.droppedVideoFrames};
      };
      return await Promise.race([test(),fault]);
    },{positions:mode==='board'?[...positions]:[],total:frames});
    assert.equal(data.src,pathToFileURL(media).href);
    assert.deepEqual(data.dimensions,[1080,1920]);
    assert(Math.abs(data.duration-frames/60)<.05 && data.rate===1 && data.audioBytes>0 && data.ended);
    if(mode==='board'){
      assert.deepEqual(data.seen.map(pair=>pair[0]),[...positions]);
      assert(data.seen.every(([n,t])=>n===frames-1 ? Math.abs(t-frames/60)<.05 : t>n/60+.1 && t<n/60+1));
    }else{
      assert(Math.abs(data.elapsed-data.duration)<3 && data.callbacks>0 && data.seen[1]>frames/60-.17 &&
        !data.events.some(([kind])=>['seeking','ratechange'].includes(kind)));
    }
    assert.equal(digest(media),sha);
    assert.equal(digest(file),source);
    assert.equal(digest(validation),pin);
    const log={mode,version:browser.version(),sha,source,method:digest(__filename),validation:pin,
       outputMuted:true,humanPlayback:false,...data};
    fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
    console.log(mode,data.elapsed,data.ended,data.callbacks,data.decoded,data.dropped);
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
