const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {spawnSync}=require('child_process');
const R=path.resolve(__dirname,'../../..'),L=path.join(__dirname,'local'),M=path.join(R,'motion-canvas/src/projects/indie-publishing-trap');
const puppeteer=require(path.join(R,'motion-canvas/node_modules/puppeteer'));
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
async function main(){
 const config=JSON.parse(fs.readFileSync(path.join(L,'visual-jobs.json'),'utf8'));
 const sample=process.argv.includes('--sample'),posters=process.argv.includes('--posters');if(!sample&&!posters&&!config.measured)throw Error('Full render needs measured narration');
 const idsArg=process.argv.find(x=>x.startsWith('--ids='));
 const selected=idsArg?config.jobs.filter(x=>idsArg.slice(6).split(',').includes(x.id)):config.jobs;
 const jobs=posters?selected.map(x=>({...x,name:'indie-publishing-critical-v3-poster-'+x.id,firstFrame:Math.floor(x.frames*.95),frames:2})):sample?selected.filter(x=>x.id==='09').map(x=>({...x,name:'indie-publishing-sample-v4',firstFrame:Math.max(0,Math.floor(x.diagram.cueTimes.at(-1)*60)-12),frames:120})):selected;
 const browser=await puppeteer.launch({headless:true,userDataDir:path.join(L,'browser-'+(process.argv.includes('--posters')?'posters':'render')),args:['--disable-gpu','--renderer-process-limit=2'],protocolTimeout:600000});
 try{const page=await browser.newPage();
 for(const j of jobs){
  const output=path.join(L,'graphics',j.name+'.mp4'),receipt=output+'.json';
  const sig={job:j,scene:sha(path.join(M,'s'+j.id+'.tsx')),visuals:sha(path.join(M,'visuals.tsx'))};
  if(fs.existsSync(receipt)&&fs.existsSync(output)&&JSON.stringify(JSON.parse(fs.readFileSync(receipt,'utf8')).inputs)===JSON.stringify(sig)){console.log('Reuse',j.id);continue}
  if(fs.existsSync(output))throw Error('Preserve existing changed output '+output);
  await page.goto('http://127.0.0.1:9331/render-worker.html');await page.waitForFunction(()=>typeof renderVideo==='function');
  const pulse=setInterval(()=>page.evaluate(()=>window.renderJob?.frame).then(n=>console.log(j.id,n+'/'+j.frames)).catch(()=>{}),20000);
  try{await page.evaluate(d=>window.renderVideo(d),{route:j.route,name:j.name,frames:j.frames,firstFrame:j.firstFrame??0,fps:60,width:1920,height:1080,exactFrameRange:true})}finally{clearInterval(pulse)}
  const result=await page.evaluate(()=>window.renderJob);if(!result.done||result.result!==0||result.errors.length)throw Error(JSON.stringify(result));
  const probe=JSON.parse(spawnSync('ffprobe',['-v','error','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','json',output],{encoding:'utf8',windowsHide:true}).stdout);
  if(+probe.streams[0].nb_frames!==j.frames)throw Error(JSON.stringify(probe));
  fs.writeFileSync(receipt,JSON.stringify({inputs:sig,sha256:sha(output),probe,result},null,2)+'\n');
  if(posters){const r=spawnSync('ffmpeg',['-v','error','-i',output,'-frames:v','1',output.replace('.mp4','.jpg')],{encoding:'utf8',windowsHide:true});if(r.status)throw Error(r.stderr)}
  console.log('Rendered',j.id);
 }
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
