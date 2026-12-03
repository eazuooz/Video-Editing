// Render only changing Motion Canvas frames, then hold the exact last frame.
// The scene has no ambient animation: each reveal settles after .55 seconds.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {spawnSync}=require('child_process');
const R=path.resolve(__dirname,'../../..'),L=path.join(__dirname,'local'),G=path.join(L,'graphics'),M=path.join(R,'motion-canvas/src/projects/indie-publishing-trap');
const puppeteer=require(path.join(R,'motion-canvas/node_modules/puppeteer'));
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
function run(args){const r=spawnSync('ffmpeg',['-v','error','-nostdin',...args],{encoding:'utf8',windowsHide:true});if(r.status)throw Error(r.stderr);}
async function main(){
 const config=JSON.parse(fs.readFileSync(path.join(L,'visual-jobs.json'),'utf8'));if(!config.measured)throw Error('Actual voice duration required');
 const control=JSON.parse(fs.readFileSync(path.join(R,'shared/publishing/video-production-control.json'),'utf8'));if(!control.indiePublishingTrap20261203.videoProductionAuthorized)throw Error('Selected production authorization required');
 const browser=await puppeteer.launch({headless:true,userDataDir:path.join(L,'browser-'+(process.argv.includes('--posters')?'posters':'render')),args:['--disable-gpu','--renderer-process-limit=2'],protocolTimeout:600000});
 try{const page=await browser.newPage();
 for(const j of config.jobs){
  const target=path.join(G,j.name+'.mp4'),receipt=target+'.json';
  const signature={job:j,scene:hash(path.join(M,'s'+j.id+'.tsx')),visuals:hash(path.join(M,'visuals.tsx')),renderer:hash(__filename)};
  if(fs.existsSync(receipt)&&JSON.stringify(JSON.parse(fs.readFileSync(receipt)).inputs)===JSON.stringify(signature)&&fs.existsSync(target)){console.log('Reuse',j.id);continue}
  if(fs.existsSync(target))throw Error('Preserve changed output '+target);
  const raw=[0,...j.diagram.cueTimes].map(t=>Math.max(0,Math.floor(t*60))).filter(f=>f<j.frames).sort((a,b)=>a-b);
  const windows=[];for(const start of raw){const end=Math.min(j.frames,start+38);if(windows.length&&start<=windows.at(-1).end)windows.at(-1).end=Math.max(end,windows.at(-1).end);else windows.push({start,end});}
  const parts=[];
  for(let i=0;i<windows.length;i++){
   const w=windows[i],next=windows[i+1]?.start??j.frames,name=j.name+'-reveal-'+i;
   const actual=path.join(G,name+'.mp4'),held=path.join(G,name+'-hold.mp4');
   await page.goto('http://127.0.0.1:9331/render-worker.html');await page.waitForFunction(()=>typeof renderVideo==='function');
   await page.evaluate(d=>window.renderVideo(d),{route:j.route,name,frames:w.end-w.start,firstFrame:w.start,fps:60,width:1920,height:1080,exactFrameRange:true});
   const result=await page.evaluate(()=>window.renderJob);if(!result.done||result.result!==0||result.errors.length)throw Error(JSON.stringify(result));
   run(['-i',actual,'-vf',`tpad=stop_mode=clone:stop=${next-w.end},setsar=1`,'-frames:v',String(next-w.start),'-c:v','libx264','-preset','veryfast','-crf','17','-threads','4','-pix_fmt','yuv420p','-an','-video_track_timescale','15360',held]);
   parts.push(held);console.log('Reveal',j.id,i+1+'/'+windows.length,'then hold',next-w.end,'frames');
  }
  const list=path.join(G,j.name+'-concat.txt');fs.writeFileSync(list,parts.map(p=>`file '${p.replaceAll('\\','/')}'`).join('\n'));
  run(['-f','concat','-safe','0','-i',list,'-c','copy','-movflags','+faststart',target]);
  const probe=JSON.parse(spawnSync('ffprobe',['-v','error','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','json',target],{encoding:'utf8',windowsHide:true}).stdout);
  if(+probe.streams[0].nb_frames!==j.frames)throw Error(JSON.stringify(probe));
  fs.writeFileSync(receipt,JSON.stringify({inputs:signature,sha256:hash(target),windows,probe,staticHolds:'exact settled-frame holds; no moving footage duplicated'},null,2)+'\n');
  console.log('Completed scene',j.id,j.frames,'frames');
 }
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
