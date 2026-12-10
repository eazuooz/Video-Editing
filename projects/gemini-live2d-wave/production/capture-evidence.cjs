const fs=require('node:fs');
const puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const root='D:/YamyamProduction/gemini-live2d-wave/report-v1';
(async()=>{
 const b=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-gpu'],userDataDir:root+'/temp/evidence-browser'});
 try{for(const[key,url]of Object.entries({google:'https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/',denier:'https://x.com/de_nier_ai/status/2130450398960091426',flow:'https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/'})){
  const p=await b.newPage();await p.setViewport({width:1920,height:1080,deviceScaleFactor:1});await p.goto(url,{waitUntil:'domcontentloaded',timeout:45000});await new Promise(r=>setTimeout(r,5000));
  await p.screenshot({path:root+'/captures/'+key+'-page.png'});const body=await p.evaluate(()=>document.body.innerText);fs.writeFileSync(root+'/captures/'+key+'-page.txt',body);console.log(key,body.slice(0,1000));await p.close();
 }}finally{await b.close();}
})();
