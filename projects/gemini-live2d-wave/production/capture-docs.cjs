const fs=require('node:fs'),puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const root='D:/YamyamProduction/gemini-live2d-wave/report-v1/captures';
(async()=>{const b=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-gpu']});
try{for(const[key,url,search]of[
 ['denier-post','https://teapaw.org/de_nier_ai/status/2130450398960091426',null],
 ['google-layers','https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/','Split any image into layers'],
 ['forge-workflow','https://live2d-workflow.pages.dev/',null]
]){const p=await b.newPage();await p.setViewport({width:1920,height:1080,deviceScaleFactor:1});await p.goto(url,{waitUntil:'networkidle2',timeout:45000});
 if(key==='denier-post'){await p.evaluate(()=>{document.querySelectorAll('video').forEach(v=>v.pause());});}
 if(search){const h=await p.evaluateHandle(t=>[...document.querySelectorAll('p,li')].find(e=>e.textContent.includes(t)),search);if(h.asElement())await h.asElement().evaluate(e=>e.scrollIntoView({block:'center'}));}
 await new Promise(r=>setTimeout(r,1500));await p.screenshot({path:root+'/'+key+'.png'});fs.writeFileSync(root+'/'+key+'.txt',await p.evaluate(()=>document.body.innerText));console.log(key);await p.close();}
}finally{await b.close();}})();
