const fs=require('node:fs');
const path=require('node:path');
const puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const root='D:/YamyamProduction/gemini-live2d-wave/report-v1';
const urls={forge:'https://live2d-workflow.pages.dev/stage/',misaka:'https://langcore-live2d-studio.togetherconsider.workers.dev/',kumi:'https://kumi0708.github.io/Live2D-like/',tagamy:'https://tagamy.com/'};
(async()=>{
 fs.mkdirSync(root+'/captures',{recursive:true});
 const browser=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',userDataDir:root+'/temp/capture-browser',args:['--window-size=1920,1080','--enable-unsafe-webgpu','--autoplay-policy=no-user-gesture-required']});
 try{for(const [key,url] of Object.entries(urls)){
  const page=await browser.newPage();await page.setViewport({width:1920,height:1080,deviceScaleFactor:1});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url,{waitUntil:'networkidle2',timeout:60000});await new Promise(r=>setTimeout(r,7000));
  await page.screenshot({path:root+'/captures/'+key+'-initial.png'});
  const info=await page.evaluate(()=>({title:document.title,text:document.body.innerText,controls:[...document.querySelectorAll('button,input,select,a')].map(e=>({tag:e.tagName,type:e.type,id:e.id,text:(e.innerText||e.getAttribute('aria-label')||'').slice(0,80),value:e.value,href:e.href})),canvas:[...document.querySelectorAll('canvas')].map(e=>({width:e.width,height:e.height,rect:e.getBoundingClientRect().toJSON()}))}));
  fs.writeFileSync(root+'/captures/'+key+'-dom.json',JSON.stringify({...info,errors},null,2));
  console.log(key,JSON.stringify({title:info.title,text:info.text.slice(0,2600),errors}));await page.close();
 }}finally{await browser.close();}
})();
