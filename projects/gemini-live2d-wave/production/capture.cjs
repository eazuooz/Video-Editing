// Record public interactive demos at their native 1920x1080 viewport.
// Never capture a low-resolution embedded X video as a substitute for native FHD.
const fs=require('node:fs');
const puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const root='D:/YamyamProduction/gemini-live2d-wave/report-v1';
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function textButton(p,text){
 const h=await p.evaluateHandle(t=>[...document.querySelectorAll('button')].find(e=>e.innerText.trim()===t||e.getAttribute('aria-label')===t),text);
 const el=h.asElement();if(!el)throw Error('Missing control: '+text);await el.click();await h.dispose();
}
async function range(p,index,value){await p.evaluate(({index,value})=>{const el=[...document.querySelectorAll('input[type=range]')][index];if(!el)throw Error('range absent');el.value=String(value);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));},{index,value});}
(async()=>{
 fs.mkdirSync(root+'/captures',{recursive:true});
 const browser=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',userDataDir:root+'/temp/record-browser',args:['--window-size=1920,1080','--enable-unsafe-webgpu','--autoplay-policy=no-user-gesture-required']});
 const log=fs.existsSync(root+'/captures/capture-ledger.json')?JSON.parse(fs.readFileSync(root+'/captures/capture-ledger.json','utf8')):[];
 async function shot(key,url,setup,actions){
  if(log.some(s=>s.key===key)&&fs.existsSync(root+'/captures/'+key+'.webm'))return;
  const p=await browser.newPage();await p.setViewport({width:1920,height:1080,deviceScaleFactor:1});await p.goto(url,{waitUntil:'networkidle2',timeout:60000});await wait(4500);if(setup)await setup(p);await wait(1800);
  const file=root+'/captures/'+key+'.webm';const recorder=await p.screencast({path:file,fps:60,quality:18});const start=Date.now();
  const events=[];async function event(label,fn){events.push({at:(Date.now()-start)/1000,label});if(fn)await fn();await p.screenshot({path:root+'/captures/'+key+'-'+events.length+'.png'});}
  try{await actions(p,event);}finally{await recorder.stop();}
  log.push({key,url,file,width:1920,height:1080,requestedFps:60,realTime:true,events,seconds:(Date.now()-start)/1000,externalCalls:'No API credentials, camera, microphone or paid generation used.'});
  fs.writeFileSync(root+'/captures/capture-ledger.json',JSON.stringify(log,null,2));console.log(key,log.at(-1).seconds);await p.close();
 }
 try{
  await shot('misaka-live','https://langcore-live2d-studio.togetherconsider.workers.dev/',async p=>{try{await textButton(p,'다시 표시하지 않기');}catch{}},async(p,e)=>{
   await e('Cursor tracking; camera remains off');await p.mouse.move(650,300,{steps:45});await wait(5000);await p.mouse.move(1250,350,{steps:45});await wait(5000);
   await e('Happy expression',()=>textButton(p,'행복'));await wait(6000);await e('Wink expression',()=>textButton(p,'윙크'));await wait(6000);
   await e('A vowel mouth',()=>textButton(p,'A'));await wait(5000);await e('O vowel mouth',()=>textButton(p,'O'));await wait(5000);
   await e('Mesh display',()=>textButton(p,'메시'));await wait(6000);await textButton(p,'메시');await textButton(p,'기본');await e('Neutral face');await wait(5000);
  });
  await shot('forge-live','https://live2d-workflow.pages.dev/stage/',async p=>{await p.click('#btn-lang');},async(p,e)=>{
   await e('Default 60-layer NB3 example');await p.mouse.move(650,300,{steps:45});await wait(7000);await p.mouse.move(1250,300,{steps:45});await wait(7000);
   await e('Open actual demo controls',()=>p.click('#btn-more-toggle'));await wait(3500);
   await e('Blink control',()=>p.click('#btn-blink'));await wait(4500);await e('Nod control',()=>p.click('#btn-nod'));await wait(5500);
   await e('Tilt control',()=>p.click('#btn-tilt'));await wait(5500);await e('Silent mouth control',()=>p.click('#btn-talk'));await wait(6000);
   await e('Original generated character 39-layer option',async()=>{const h=await p.evaluateHandle(()=>[...document.querySelectorAll('button')].find(b=>b.innerText.includes('39')));await h.asElement().click();await h.dispose();});await wait(7000);
   await p.mouse.move(620,400,{steps:45});await wait(5000);await p.mouse.move(1280,280,{steps:45});await wait(5000);
  });
  await shot('kumi-live','https://kumi0708.github.io/Live2D-like/',null,async(p,e)=>{
   await e('Automatic motion and cursor');await p.mouse.move(500,320,{steps:45});await wait(6000);await p.mouse.move(1100,300,{steps:45});await wait(6000);
   await e('Mesh display',()=>p.click('#t-mesh'));await wait(6500);await e('Manual face angle parameter',()=>range(p,0,25));await wait(6000);await range(p,0,-25);await wait(6000);
   await e('Reset automatic motion',()=>p.click('#b-unpin'));await p.click('#t-mesh');await wait(4500);
   await e('Click reaction and spring settling',()=>p.click('#b-react'));await wait(7000);await p.mouse.move(800,440);await p.mouse.down();await p.mouse.move(950,440,{steps:25});await p.mouse.up();await wait(6500);
  });
  await shot('tagamy-live','https://tagamy.com/',null,async(p,e)=>{
   await e('Homepage avatar');await wait(7000);
   for(const [url,label]of [['https://blog.tagamy.com/','Blog card'],['https://diary.tagamy.com/','Diary card'],['https://novel.tagamy.com/','Novel card']]){
    await e(label,async()=>{const h=await p.evaluateHandle(u=>[...document.querySelectorAll('a')].filter(a=>a.href.replace(/\/$/,'')===u.replace(/\/$/,'')).at(-1),url);if(!h.asElement())throw Error('Missing card '+url);await h.asElement().hover();await h.dispose();});await wait(8500);
   }
   await e('2.5D strength toggle',()=>textButton(p,'2.5D強め'));await wait(6500);await e('Pause avatar',()=>textButton(p,'一時停止'));await wait(5000);
  });
 }finally{await browser.close();}
})();
