const fs=require('node:fs'),path=require('node:path'),puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const L=path.resolve(__dirname,'local/report-v1'),Q=path.join(L,'qa');
(async()=>{
 const b=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-gpu'],userDataDir:'D:/YamyamProduction/gemini-live2d-wave/report-v1/work/review-browser'});
 try{
  const p=await b.newPage();await p.setViewport({width:1365,height:900});await p.goto('http://127.0.0.1:9349/',{waitUntil:'networkidle0'});await p.waitForFunction(()=>document.querySelector('video')?.readyState>=2);
  await p.evaluate(async()=>{const v=document.querySelector('video');v.muted=true;v.currentTime=70;await v.play()});await new Promise(r=>setTimeout(r,3500));
  const playback=await p.evaluate(()=>{let v=document.querySelector('video');return {width:v.videoWidth,height:v.videoHeight,time:v.currentTime,duration:v.duration,error:v.error?.message||null}});if(playback.time<=71||playback.error)throw Error(JSON.stringify(playback));await p.screenshot({path:path.join(Q,'playback-desktop.png')});
  await p.setViewport({width:375,height:812});await p.evaluate(()=>document.querySelector('video').pause());await p.screenshot({path:path.join(Q,'playback-mobile.png')});const mobile=await p.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));if(mobile.scroll>mobile.width+1)throw Error('Horizontal overflow');
  const url='https://www.yamyamcoding.com/4320b1ff-a61e-812a-a7c5-ee8b4e07b79b';await p.setViewport({width:1365,height:900});const response=await p.goto(url,{waitUntil:'networkidle2',timeout:60000});await new Promise(r=>setTimeout(r,2000));
  const wiki=await p.evaluate(()=>({title:document.title,text:document.body.innerText.slice(0,20000),images:Array.from(document.images).filter(i=>i.naturalWidth>100).length}));await p.screenshot({path:path.join(Q,'wiki-homepage.png')});wiki.status=response.status();wiki.url=url;wiki.articleVerified=wiki.text.includes('그림 한 장을 움직이는 캐릭터로')&&wiki.text.includes('LangCore')&&wiki.text.includes('kumi0708');
  fs.writeFileSync(path.join(Q,'browser-review.json'),JSON.stringify({playback,mobile,wiki,humanListening:false},null,2));console.log(JSON.stringify({playback,mobile,wiki:{status:wiki.status,articleVerified:wiki.articleVerified,images:wiki.images}}));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
