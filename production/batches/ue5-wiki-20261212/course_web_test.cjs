const puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const fs=require('node:fs'), path=require('node:path');
const base='D:/YamyamProduction/ue5-wiki/v1',url='http://127.0.0.1:9395/';
(async()=>{
const browser=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-gpu','--disable-background-networking','--mute-audio'],userDataDir:fs.mkdtempSync(path.join(base,'temp','course-'))});
try{
const page=await browser.newPage(), errors=[];
page.on('pageerror',e=>errors.push(String(e)));page.on('response',r=>{if(r.status()>=400 && !r.url().endsWith('/favicon.ico'))errors.push([r.status(),r.url()])});
await page.setViewport({width:1280,height:880});await page.goto(url);
await page.waitForSelector('.row button',{timeout:5000});
const results=await page.evaluate(async()=>{
 const rows=Array.from(document.querySelectorAll('.row'));
 if(rows.length!==10)throw Error('wrong number of lessons');
 const keys=rows.map(a=>a.querySelector('.num').innerText);
 const all=[];
 for(const el of rows){
   const btn=el.querySelector('button');if(!btn)continue;
   const key=el.querySelector('.num').innerText;
   const v=document.querySelector('video');
   btn.click();v.muted=true;
   await v.play();v.pause();
   for(const link of document.querySelectorAll('#assets a')){
     if(link.href.endsWith('.mp4')){
       link.click();await v.play();v.pause();
       if(v.videoWidth!==1920||v.videoHeight!==1080||v.duration<30)throw Error('video size');
       for(let i of [1,Math.floor(v.duration/2),v.duration-1]){
         await new Promise((ok,no)=>{v.onseeked=ok;v.onerror=no;v.currentTime=i});if(Math.abs(v.currentTime-i)>.1)throw Error('bad seek')
       }
       all.push([key,link.href.slice(-17),v.duration]);
     }else if(link.href.endsWith('.srt')){
       const text=await (await fetch(link.href)).text();if(!text.includes('-->'))throw Error('missing subtitle')
     }
   }
 }
 const first=rows[0].querySelector('button');first.click();
 await document.querySelector('video').play();document.querySelector('video').pause();
 return {keys,all};
});
await page.evaluate(()=>scrollTo(0,0));await page.screenshot({path:base+'/review/course-desktop.jpg',quality:90});
await page.setViewport({width:375,height:812,isMobile:true,deviceScaleFactor:1});
await page.screenshot({path:base+'/review/course-mobile.jpg',quality:93});
results.overflow=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
await page.goto(url+'index.html#ep-6.2');await page.waitForSelector('#screen canvas',{timeout:5000});
await page.evaluate(async()=>{const vid=document.querySelector('#screen video');await vid.play();vid.pause();if(!vid.videoWidth)throw Error('no lab video')});
results.errors=errors;
if(results.overflow||errors.length||!results.all.length)throw Error(JSON.stringify(results));
fs.writeFileSync(path.join(base,'review/course-web.json'),JSON.stringify(results,null,2));console.log(JSON.stringify(results));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})