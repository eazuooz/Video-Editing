const fs=require('fs'),path=require('path');
const puppeteer=require('puppeteer');
const work='D:/YamyamProduction/reference-video-20261210/analysis-v1';
const modes=['pipeline','projection','coverage','interpolation','painter','depth_cell','earlyz','ordering','compute','height_grid','wave_update','handoff','compile','stutter','cache','recap'];
const selected=process.argv.find(x=>x.startsWith('--modes='))?.slice(8).split(',')??modes;
const still=process.argv.includes('--stills');
const heights=[0,1,2].map(n=>JSON.parse(fs.readFileSync(`${work}/unity-review-v2/water-frame-${String(n).padStart(3,'0')}.json`,'utf8')));
(async()=>{
 const browser=await puppeteer.launch({headless:true,args:['--disable-gpu','--no-sandbox'],defaultViewport:{width:1920,height:1080}});
 try{
  for(const mode of selected){
   const page=await browser.newPage();page.on('pageerror',e=>console.error(mode,e.message));
   await page.goto('http://127.0.0.1:9343/render-worker.html',{waitUntil:'networkidle0',timeout:60000});
   const job={mode,seconds:8,heightFrames:heights,still};
   await page.evaluate(job=>{window.renderDiagram(job).catch(e=>{window.renderJob??={};window.renderJob.error=e.stack;window.renderJob.done=true;});},job);
   let last=-1;
   for(let n=0;n<720;n++){
    await new Promise(r=>setTimeout(r,1000));const state=await page.evaluate(()=>window.renderJob);
    if(!state&&n>8)throw new Error('Renderer state lost after page reload; rerun once Vite dependencies are warm.');
    if(state?.frame!==last&&n%10===0){console.log(mode,state?.frame??0);last=state?.frame;}
    if(state?.done){
     if(state.error||state.errors?.length||(!still&&state.result!==0))throw new Error(JSON.stringify(state));
     if(still){const url=await page.evaluate(()=>window.still);fs.mkdirSync(`${work}/diagram-review`,{recursive:true});fs.writeFileSync(`${work}/diagram-review/${mode}.png`,Buffer.from(url.split(',')[1],'base64'));}
     fs.mkdirSync(`${work}/diagrams`,{recursive:true});fs.writeFileSync(`${work}/diagrams/${mode}.${still?'still.':''}receipt.json`,JSON.stringify({...state,mode,seconds:8,softwareCanvas:true,still},null,2));console.log('DONE',mode);break;
    }
    if(n===719)throw new Error('Render timeout '+mode);
   }
   await page.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
