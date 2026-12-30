// Run with node game-capture.cjs [plan | sample | take IDs]. Uses only the bundled playtest.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {spawn,execFileSync} = require('node:child_process');
const {once} = require('node:events');
const root = path.resolve(__dirname, '../../../..');
const {productionJobSettings,assertProductionOutputs} = require(path.join(root,'scripts/production-storage.cjs'));
const out = 'D:/YamyamProduction/sakurai-audit-20261230/c13-game';
const {environment,paths} = productionJobSettings('sakurai-audit-20261230', 'c13-game');
for(const [key,dir] of Object.entries(environment)){
  process.env[key] = path.join(out, path.relative(paths.root,dir));
  assertProductionOutputs([process.env[key]]);
  fs.mkdirSync(process.env[key],{recursive:true});
}
assertProductionOutputs([out,...Object.keys(environment).map(k=>process.env[k])]);
const game = path.resolve(__dirname, '../../playtest');
const base = require('../capture-story-takes.json').takes.filter(t=>t.status==='finished');
const story = require('../../playtest/story-state.cjs');
const fps = 60;
const tools = {windowsHide:true,encoding:'utf8'};
const file = (name,ext)=>path.join(out,name+'.'+ext);
const save = (name,m)=>fs.writeFileSync(file(name,'json'), JSON.stringify(m,null,2)+'\n');
const sha = p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const inputs = Object.fromEntries(['index.html','story-state.cjs'].map(n=>[n,sha(path.join(game,n))]));
const add = (id,scene,focus,seconds,actions)=>({id,scene,focus,seconds,actions:actions.map(([triggerSeconds,action])=>({triggerSeconds,action}))});
const fresh = [
 add('repeat-unasked','13','대화를 닫아도 첫 인사 유지. 질문 뒤에만 대화가 달라집니다.',34,[
   [1.1,'start-skip'],[2.35,'close'],[3,'talk-guard'],[9.2,'close'],[11.2,'talk-guard'],[18.6,'ask-rule'],[24.5,'close'],[25.5,'talk-guard']]),
 add('seal-access','05','나 → 동료 → 동료 부재 → 내게 돌려받기',52,[
   [.7,'start-skip'],[1.7,'close'],[2.35,'take-seal'],[5.6,'close'],[6.4,'talk-guard'],[11.2,'close'],
   [12,'give-companion'],[15.45,'close'],[16.3,'talk-guard'],[21.9,'close'],[22.6,'rest-companion'],
   [26.4,'close'],[27.3,'talk-guard'],[32.7,'ask-seal'],[39.3,'close'],[40.1,'recover-seal'],[44,'close'],[44.8,'talk-guard']]),
 add('harbor-title','01','항구 마을 소개와 첫 행동 선택',11,[[4.5,'start-skip'],[7.3,'close']])
];
const site = ['talk-guard','read-note','take-seal','give-companion','rest-companion','call-companion','recover-seal','road'];
function plan(t){
  let s=story.create();
  const frames=Math.round(t.seconds*fps);
  const actions=t.actions.map(({triggerSeconds,action},i)=>{
    const clickFrame=Math.round(triggerSeconds*fps);
    const resultFrame=clickFrame+(site.includes(action)?42:action==='detour'?144:['enter-harbor','drive','feed'].includes(action)?60:0);
    const next=t.actions[i+1];
    const endFrame=next?Math.round(next.triggerSeconds*fps):frames;
    assert(resultFrame<endFrame);
    s=story.act(s,action);
    const event=s.events.at(-1);
    assert(event.accepted);
    return {action,clickFrame,resultFrame,triggerSeconds:clickFrame/fps,resultSeconds:resultFrame/fps,endSeconds:endFrame/fps,
      line:s.dialogue?.text||null,choices:s.dialogue?.choices||[],event,state:Object.fromEntries(Object.entries(s).filter(([k])=>!['events','dialogue'].includes(k)))};
  });
  return {id:t.id,scene:t.scene,focus:t.focus,seconds:frames/fps,frames,actions};
}
// These four earlier takes are superseded by the new control, full handover and return shots.
const replaced=new Set(['guard-first','owner-chain','observe-question-memory','verify-unshared-first']);
const takes=[...fresh,...base.filter(t=>!replaced.has(t.id))].map(plan);
// Keep the first cut usable, including its filenames. The alternate reuses
// the same inputs and timing with the guard approached from the west.
takes.push({...takes.find(t=>t.id==='observe-drive-result'),id:'drive-west'});
const option=process.argv.slice(2);
if(option[0]==='plan'||!fs.existsSync(file('takes','json')))save('takes',takes);
if(option[0]==='plan')process.exit(0);

async function capture(browser,t,sample) {
  const p=await browser.newPage();
  const errors=[];
  p.on('pageerror',e=>errors.push(String(e)));
  await p.setViewport({width:1920,height:1080,deviceScaleFactor:1});
  await p.setOfflineMode(true);
  await p.evaluateOnNewDocument(()=>{
    // The original callbacks advance exactly once per 1/60 second, independent of encoding speed.
    window.gameFrame=0;
    const pending=[];
    window.requestAnimationFrame=cb=>{window.drawGame=cb;return 1;};
    window.setTimeout=(cb,ms)=>pending.push({cb,at:gameFrame+Math.round(ms*.06)});
    window.advanceTimers=()=>{
      for(let i=pending.length-1;i>=0;i--)if(pending[i].at<=gameFrame) pending.splice(i,1)[0].cb();
    };
  });
  await p.goto(pathToFileURL(path.join(game,'index.html')).href);
  await p.addScriptTag({path:path.join(__dirname,'game-stage.js')});
  await p.evaluate(async take=>{await document.fonts.ready;window.startCapture(take.actions,take.id);}, t);
  const videoPath=file(t.id,'mp4');
  let enc,exit,stderr='';
  const t0=Date.now();
  if(!sample){
    assert(!fs.existsSync(videoPath),'Preserve existing take '+videoPath);
    enc=spawn('ffmpeg',['-v','error','-n','-f','image2pipe','-framerate','60','-threads','1','-c:v','mjpeg','-i','pipe:0',
      '-an','-filter_threads','1','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-threads','3',
      '-crf','15','-g','120','-movflags','+faststart','-video_track_timescale','90000',videoPath],
      {windowsHide:true,stdio:['pipe','ignore','pipe']});
    enc.stderr.on('data',k=>stderr+=k);
    exit=once(enc,'close');
  }
  try{
    for(let i=0;i<t.frames;i+=8){
      const batch=await p.evaluate((first,last,sample)=>window.grabFrames(first,last,sample),i,Math.min(i+8,t.frames),sample);
      for(const [n,data] of batch){
        const b=Buffer.from(data,'base64');
        if(sample)fs.writeFileSync(file(t.id+'-'+n,'jpg'),b);
        else if(!enc.stdin.write(b))await once(enc.stdin,'drain');
      }
    }
    if(enc){
      enc.stdin.end();
      const [code]=await exit;assert.equal(code,0,stderr);
    }
    const results=await p.evaluate(()=>window.takeResults);
    assert.deepEqual(errors,[]);
    assert.equal(results.length,t.actions.length);
    for(let i=0;i<results.length;i++) {
      const a=t.actions[i],m=results[i];
      assert.deepEqual(m.event,a.event,t.id+' '+a.action);
      assert.deepEqual(m.choices,a.choices);
      assert.equal(m.line,a.line);
      assert.equal(m.resultFrame,a.resultFrame);
      a.button=m.button;
    }
    if(!sample){
      const probe=JSON.parse(execFileSync('ffprobe',['-v','error','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','json',videoPath],tools)).streams[0];
      assert.equal(probe.width,1920);
      assert.equal(probe.height,1080);
      assert.equal(probe.r_frame_rate,'60/1');
      assert.equal(+probe.nb_frames,t.frames);
      save(t.id,{...t,inputs,probe,sha256:sha(videoPath),source:'playtest/index.html, original UI events, camera and HUD rendered at 60 fixed steps per second',path:videoPath});
    }
    console.log(t.id, t.frames, 'frames', (Date.now()-t0)/1000, 's');
  }finally{
    if(enc&&!enc.stdin.writableEnded)enc.stdin.end();
    await p.close();
  }
}
(async()=>{
  const pp=require(path.join(root,'motion-canvas/node_modules/puppeteer-core'));
  const browser=await pp.launch({headless:true,executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',
    args:['--disable-gpu','--disable-accelerated-2d-canvas','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run'],
    protocolTimeout:120000});
  try{
    const sample=option[0]==='sample';
    const ids=sample?option.slice(1):option;
    const list=ids.length?ids.map(id=>takes.find(t=>t.id===id)):takes.filter(t=>!fs.existsSync(file(t.id,'json')));
    for(const take of list){assert(take,'Unknown take'); await capture(browser,take,sample);}
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
