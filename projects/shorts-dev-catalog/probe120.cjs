// Local-only candidate. Invoke through the guarded board120.py entry point.
const fs = require('node:fs');
const {join, resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const [root, mode, id, key, pin, candidate, edition, clock, seekCount] = process.argv.slice(2);
assert.equal(resolve(root).replaceAll('\\','/').toLowerCase(), 'd:/yamyamproduction/shorts-dev-catalog/v1');
assert.equal(id,'120');
assert.equal(fs.realpathSync.native(root).replaceAll('\\','/').toLowerCase(),'e:/yamyamproduction/shorts-dev-catalog/v1');
assert(['player','board','continuous'].includes(mode) && /^[0-9a-f]{20}$/.test(key));
const read = path => JSON.parse(fs.readFileSync(path, 'utf8'));
const digest = path => crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex');
const qa=join(root,'review',id,'edition-'+key);
const validation=join(qa,'decoded.json');
assert.equal(digest(validation), pin);
const board=mode!=='player';
assert(board ? /^[0-9a-f]{20}$/.test(candidate) : candidate==='player');
const lease=read(process.env.REVISED_BOARD_LEASE);
assert.equal(lease.pid,process.ppid);
assert.equal(lease.phase,'pc-'+id+'-'+mode);
assert.equal(read(join(root,'work','worker.json')).pid,process.ppid);
const file=board ? join(qa,'board-'+candidate,'review.html') : join(root,'output',id,'player.html');
const media=join(root,'output',id,'captioned.mp4');
const sha=read(validation).files['captioned.mp4'];
const source=digest(file);
const result=join(qa,mode+(board?'-'+source.slice(0,16):'')+'-playback.json');
const spans=read(join(qa,'subtitles.json'));
const {frames,n,inputs,samples48,localReviewOnly,humanApproved,subtitles}=read(validation);
assert.equal(n,Number(id));
assert.equal(localReviewOnly,true);
assert.equal(humanApproved,false);
assert.equal(digest(join(qa,'subtitles.json')),subtitles);
assert.equal(digest(join(qa,'inputs.json')),inputs);
assert.equal(inputs,edition);
assert(/^[0-9a-f]{64}$/.test(edition) && /^[0-9a-f]{64}$/.test(clock));
const meta=read(join(qa,'inputs.json'));
assert.equal(meta.n,n);
assert.equal(meta.localReviewOnly,true);
assert.equal(meta.humanApproved,false);
assert.equal(meta.frameCount,frames);
assert.equal(meta.subtitles,subtitles);
assert.equal(meta.clock,clock);
assert.equal(meta.programs['assembly120.py'],digest(join(__dirname,'assembly120.py')));
assert.equal(inputs.slice(0,20),key);
assert.equal(digest(join(qa,'timeline.json')),read(join(qa,'inputs.json')).clock);
const job=read(join(qa,'timeline.json'));
assert.equal(job.n,n);
assert.equal(job.plan,'19ae60f31881d6da788fa97224800f95ac8befd1fd8ff955ea137558ea8cd423');
assert.equal(job.plan,meta.plan);
assert.equal(job.plan,digest(join(__dirname,'plans','120.json')));
assert.equal(read(validation).plan,job.plan);
assert.equal(digest(join(qa,'timeline.json')),clock);
assert.equal(job.sourceAudio,false);
assert.equal(job.localReviewOnly,true);
const proof=read(validation);
assert.equal(proof.cover.sourceFrame,9581);
assert.equal(proof.cover.pts,159684);
assert.equal(proof.cover.shot,'G1');
assert.equal(proof.cover.window,'G1a');
assert.equal(proof.cover.scale,'1/1000');
assert.equal(proof.cover.clip,'Qhiagc1pmUg');
assert.deepEqual(proof.cover.viewport,[420,0,1080,1080]);
assert.equal(proof.cover.independent,true);
assert.equal(proof.cover.frame,null);
assert.equal(job.gate.acceptedRaw,true);
assert.equal(job.gate.listened,true);
assert.deepEqual(job.gate.holds,[]);
assert.equal(job.rate,48000);
assert.equal(job.paddingSamples,0);
assert.equal(job.voice,meta.voice);
assert.equal(job.audit,meta.audit);
assert.equal(job.pcmSha,meta.pcm);
assert.equal(job.shots.length,19);
assert.equal(job.gameFrames+job.engineFrames,frames);
assert.deepEqual(proof.coverage,{game:job.gameFrames,unity:job.engineFrames,sourceAudio:false});
assert.deepEqual(proof.edits.map(e=>[e.shot,e.window,e.viewport]),[
  ['G1','G1a',[420,0,1080,1080]],['G2','G2b',[420,0,1080,1080]]
]);
for(const edit of proof.edits) {
  assert.equal(edit.clip,proof.cover.clip);
  assert.equal(edit.scale,proof.cover.scale);
  const group=job.cues.filter(c=>c.shot===edit.shot);
  assert.equal(edit.firstPts,group[0].sourcePts[0]);
  assert(edit.endPts>group.at(-1).sourcePts.at(-1));
}
assert.equal(job.fps,60);
assert.equal(job.frames,frames);
assert.equal(job.samples48,samples48);
assert.equal(frames,Math.ceil(samples48/800));
assert.equal(spans.length,68);
assert.equal(job.cues.length,spans.length);
if(board) assert.equal(read(join(qa,'board-'+candidate,'stage.json')).files['review.html'],source);
assert.equal(digest(media),sha);
assert(!fs.existsSync(result));
const english=read(join(qa,'english.json'));
assert.equal(digest(join(qa,'english.json')),meta.english);
assert.equal(proof.english,meta.english);
assert.deepEqual(english.holds,[]);
const positions=new Set();
for (const [i,c] of spans.entries()) {
  assert.equal(c.id,i+1);
  const cue=job.cues[i];
  assert.equal(c.id,cue.id);
  assert.equal(c.ko,cue.ko);
  assert.equal(c.en,english.corrections[String(c.id)] ?? cue.en);
  assert(Number.isInteger(c.start) && Number.isInteger(c.end));
  assert.equal(c.start,cue.captionStart);
  assert.equal(c.end,cue.captionEnd);
  assert.equal(c.start,Math.ceil(cue.start48/800));
  assert.equal(c.end,Math.ceil(cue.end48/800));
  assert(c.start >= (i ? spans[i-1].end : 0) && c.end<=frames);
  assert(c.start<c.end);
  for (const f of [c.start,Math.floor((c.start+c.end)/2),c.end-1])
    if (f<=frames-45) positions.add(f);
}
positions.add(frames-1);
assert.equal(positions.size,Number(seekCount));
const {chromium}=require(join(root,'work/qa-browser/node_modules/playwright-core'));
async function run(){
  const tmp=join(root,'temp');
  const browser=await chromium.launch({channel:'chrome',headless:true,timeout:30000,
    env:{...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp},args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
  try{
    const page=await browser.newPage({viewport:{width:board?1366:375,height:860}});
    await page.route(/^https?:/,route=>route.abort());
    await page.goto(pathToFileURL(file).href+'#e'+id,{waitUntil:'load'});
    if(board){
      assert.equal(await page.locator('article').count(),208);
      const excluded=await page.locator('article[data-stage="excluded"]').evaluateAll(els=>els.map(el=>el.id));
      assert.deepEqual(excluded,['e101','e102','e104','e105','e107','e108','e109']);
      for(const kept of [117,118,119,130]) {
        const path=join(root,'output',String(kept),'captioned.mp4');
        assert.equal(await page.locator('#e'+kept+' video').getAttribute('src'),pathToFileURL(path).href);
      }
      const card=page.locator('#e'+id);
      assert.equal(await card.locator('h2').innerText(),read(join(__dirname,'trials','120-copy-v1.json')).ko.title);
      await page.locator('#stage').selectOption('video');
      await page.locator('#term').fill(id);
      assert(await page.locator('#e'+id).isVisible());
      assert.equal(await page.locator('#e'+id).getAttribute('data-stage'),'video');
      assert.equal(await page.locator('#e'+id+' a[href$="/player.html"]').getAttribute('href'),
        pathToFileURL(join(root,'output',id,'player.html')).href);
    }
    const video=page.locator(board?'#e'+id+' video':'video');
    assert.equal(await video.count(),1);
    assert.equal(await video.getAttribute('poster'),pathToFileURL(join(root,'output',id,'cover.jpg')).href);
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
    assert.equal(digest(join(qa,'inputs.json')),edition);
    assert.equal(digest(join(qa,'timeline.json')),clock);
    assert.equal(read(process.env.REVISED_BOARD_LEASE).token,lease.token);
    const log={mode,location:pathToFileURL(file).href,version:browser.version(),sha,source,method:digest(__filename),validation:pin,
       outputMuted:true,humanPlayback:false,...data};
    const events=[...data.events];
    while(events.length && events[0][0]==='waiting' && events[0][1]===0) events.shift();
    const interrupted=mode!=='board' && events.map(event=>event[0]).join(',')!=='playing,pause,ended';
    if(interrupted || data.videoBytes<=0 || data.dropped || (mode!=='board' && (data.callbacks<frames-1 || data.decoded!==frames))){
      fs.writeFileSync(result+'.incomplete-'+Date.now(),JSON.stringify(log,null,2)+'\n',{flag:'wx'});
      throw Error('Incomplete browser playback');
    }
    fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n',{flag:'wx'});
    console.log(mode,data.elapsed,data.ended,data.callbacks,data.decoded,data.dropped);
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
