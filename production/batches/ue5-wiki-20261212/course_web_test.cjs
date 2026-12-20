const puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const fs=require('node:fs'), path=require('node:path');
const base='D:/YamyamProduction/ue5-wiki/v1',url='http://127.0.0.1:9395/';
(async()=>{
const browser=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-gpu','--disable-background-networking','--mute-audio'],userDataDir:fs.mkdtempSync(path.join(base,'temp','course-'))});
try{
const page=await browser.newPage(), errors=[];
// A temporary test server gives these buttons a disposable queue. Never
// exercise a pause/play round trip against the running lecture production.
const sandbox=process.env.UE_TEST_SWITCH;
if(sandbox){
 if(!/^\d{4,5}$/.test(sandbox)||sandbox==='9396')throw Error('Expected an isolated port');
 await page.evaluateOnNewDocument(port=>{
   const original=window.fetch.bind(window);
   window.fetch=(url,opts)=>original(typeof url==='string'?url.replace('http://127.0.0.1:9396/','http://127.0.0.1:'+port+'/'):url,opts);
 },sandbox);
}
page.on('pageerror',e=>errors.push(String(e)));page.on('response',r=>{if(r.status()>=400 && !r.url().endsWith('/favicon.ico'))errors.push([r.status(),r.url()])});
await page.setViewport({width:1280,height:880});await page.goto(url);
await page.waitForSelector('.row button',{timeout:5000});
if(await page.evaluate(()=>document.querySelectorAll('.row button').length<10)){
 await page.waitForFunction(()=>['제작 일시정지','제작 이어가기'].includes(document.querySelector('#runText')?.textContent),{timeout:8000});
 if(sandbox){
   for(const next of ['제작 이어가기','제작 일시정지']){
     await page.click('#runButton');
     await page.waitForFunction(t=>document.querySelector('#runText').textContent===t,{timeout:6000},next);
   }
 }
}
const results=await page.evaluate(async()=>{
 const rows=Array.from(document.querySelectorAll('.row'));
 if(rows.length!==10)throw Error('wrong number of lessons');
 const keys=rows.map(a=>a.querySelector('.num').innerText);
 const all=[], subtitles=[],review=[];
 const snapshot=(await (await fetch('/status.json',{cache:'no-store'})).json()).rows;
 for(const el of rows){
   const btn=el.querySelector('button');if(!btn)continue;
   const key=el.querySelector('.num').innerText;
   const v=document.querySelector('video');
   btn.click();v.muted=true;
   await v.play();v.pause();
   const row=snapshot.find(r=>r.k===key);
   const jump=document.querySelector('#jump'),options=Array.from(jump.options);
   if(options.length!==row.n||row.list.length!==row.n||options.some((opt,i)=>
      Math.abs(Number(opt.value)-row.list[i][0])>.00001||!opt.textContent.endsWith(row.list[i][1])))
     throw Error('Scene list mismatch in '+key);
   const selectIndex=options.length-1;
   const last=Number(options[selectIndex].value);
   await new Promise((ok,no)=>{
     const timer=setTimeout(()=>no(Error('Scene seek stalled '+key)),5000);
     v.addEventListener('seeked',()=>{clearTimeout(timer);ok()},{once:true});
     jump.selectedIndex=selectIndex;jump.dispatchEvent(new Event('change'));
   });
   v.pause();
   if(Math.abs(v.currentTime-last)>.25)throw Error('Wrong scene '+key);
   const links=Array.from(document.querySelectorAll('#assets a'));
   if(!links.some(a=>a.hash==='#lab-'+key))throw Error('Missing guide link '+key);
   const listen=links.find(a=>a.pathname.endsWith('/listen.html'));
   let speech=0;
   {
     if(!listen)throw Error('Missing audio review '+key);
     const resp=await fetch(listen.href);
     if(!resp.ok)throw Error('Broken '+listen.href);
     const doc=new DOMParser().parseFromString(await resp.text(),'text/html');
     const buttons=Array.from(doc.querySelectorAll('article button'));
     speech=buttons.length;
     if(speech!==row.n||doc.querySelector('video')?.getAttribute('src')!==key+'.captioned.mp4'
       ||doc.querySelector('header a')?.getAttribute('href')!=='../../course.html#'+key
       ||doc.querySelectorAll('article p[lang=en]').length!==row.n
       ||buttons.some((button,i)=>{
         const time=button.getAttribute('onclick')?.match(/currentTime=([\d.]+)/);
         return !time||Math.abs(Number(time[1])-row.list[i][0])>.02;
       }))throw Error('Audio review timeline mismatch '+key);
   }
   review.push({key,scenes:options.length,speech,last});
   for(const link of document.querySelectorAll('#assets a')){
     const pathname=new URL(link.href).pathname;
     if(pathname.endsWith('.mp4')){
       link.click();await v.play();v.pause();
       if(v.videoWidth!==1920||v.videoHeight!==1080||v.duration<30)throw Error('video size');
       for(let i of [1,Math.floor(v.duration/2),v.duration-1]){
         await new Promise((ok,no)=>{v.onseeked=ok;v.onerror=no;v.currentTime=i});if(Math.abs(v.currentTime-i)>.1)throw Error('bad seek')
       }
       all.push([key,pathname.split('/').at(-1),v.duration]);
     }else if(pathname.endsWith('.srt')){
       const text=await (await fetch(link.href)).text();if(!text.includes('-->'))throw Error('missing subtitle')
       subtitles.push(pathname.split('/').at(-1));
     }
   }
 }
 const first=document.querySelector('.row button');first.click();
 await document.querySelector('video').play();document.querySelector('video').pause();
 const hidden=document.querySelector('#production').hidden;
 if(all.length===20&&!hidden)throw Error('Production switch remained visible after completion');
 return {keys,all,subtitles,review,book:document.querySelector('#book').textContent,production:hidden?'검수 대기':document.querySelector('#runLabel').textContent,
     sections:[...document.querySelectorAll('#table h2')].map(h=>h.textContent),
     titleRows:rows.map((row,i)=>keys[i]+' '+row.querySelector('strong').textContent)};
});
const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,'batch.json'),'utf8'));
const expected=manifest.notes.filter(n=>manifest.policy.activeSelection.includes(n.key));
const groups=[...new Set(expected.map(n=>manifest.chapters[n.key.split('.')[0]]))];
if(results.book!==manifest.bookTitle||JSON.stringify(results.sections)!==JSON.stringify(groups)||expected.some((n,i)=>n.topic!==results.titleRows[i]))throw Error('Book or section title mismatch');
// Exercise the real media-ended event, including the end of the ready run.
// A missing episode must never jump ahead to the next available export.
results.continuations=[];
const course=['2.3','5.4','6.1','6.2','6.3','6.4','7.1','7.2','7.3','7.4'];
const playable=new Set(results.all.map(entry=>entry[0]));
for(const [i,k] of course.entries()){
 if(!playable.has(k))continue;
 const next=k!=='2.3'&&playable.has(course[i+1])?course[i+1]:null;
 await page.evaluate(async key=>{
   const v=document.querySelector('video');
   document.getElementById('row-'+key).querySelector('button').click();
   v.muted=true;
   await v.play();
   v.currentTime=v.duration-.18;
 },k);
 await page.waitForFunction((from,to)=>{
   const v=document.querySelector('video');
   if(!to)return v.ended&&v.currentSrc.includes('/'+from+'.captioned.mp4');
   return v.currentSrc.includes('/'+to+'.captioned.mp4')&&v.readyState>=2&&!v.paused&&v.currentTime>0;
 },{timeout:12000},k,next);
 await page.evaluate(()=>document.querySelector('video').pause());
 results.continuations.push([k,next]);
}
await page.evaluate(async()=>{
 document.querySelector('.row button').click();
 const v=document.querySelector('video');
 await v.play();v.pause();
});
await page.evaluate(()=>scrollTo(0,0));await page.screenshot({path:base+'/review/course-desktop.jpg',quality:90});
await page.setViewport({width:375,height:812,isMobile:true,deviceScaleFactor:1});
await page.screenshot({path:base+'/review/course-mobile.jpg',quality:93});
results.overflow=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
await page.goto(url+'review/course-preflight/guide.html#lab-6.2');
const guide=await page.evaluate(()=>({lessons:document.querySelectorAll('section').length,steps:document.querySelectorAll('article').length,
  hasCorrection:document.body.textContent.includes('방금 연결한 칸 바로 아래에 10'),overflow:document.documentElement.scrollWidth-innerWidth,
  titles:[...document.querySelectorAll('section h2')].map(el=>el.textContent)}));
if(expected.some((n,i)=>n.topic!==guide.titles[i]))throw Error('Guide titles out of order');
if(guide.lessons!==10||guide.steps!==319||!guide.hasCorrection||guide.overflow)throw Error(JSON.stringify(guide));
results.guide=guide;
if(await page.evaluate(keys=>keys.some(key=>!document.getElementById('lab-'+key)),results.keys))
 throw Error('Missing lesson anchor in guide');
const latest=await page.evaluate(async()=>(await (await fetch('/status.json',{cache:'no-store'})).json()).rows);
const files=[...results.all.map(r=>r[1]),...results.subtitles].sort();
const required=latest.filter(r=>r.ready).flatMap(({k})=>['clean.mp4','captioned.mp4','ko.srt','en.srt'].map(ext=>k+'.'+ext)).sort();
if(JSON.stringify(files)!==JSON.stringify(required))throw Error('Review inventory changed or missing an export. Recheck '+required.filter(f=>!files.includes(f)));
for(const {key,last} of results.review){
 await page.goto(url+'review/'+key+'-assembly/listen.html');
 await page.waitForFunction(()=>document.querySelector('video')?.readyState>=1);
 await page.evaluate(()=>{document.querySelector('video').muted=true;document.querySelector('article:last-of-type button').click()});
 await page.waitForFunction(t=>{
   const v=document.querySelector('video');
   const card=document.querySelector('article:last-of-type[aria-current]')?.getBoundingClientRect();
   return !v.paused&&!v.seeking&&v.currentTime>=t-.01&&card&&card.top<innerHeight
      &&card.top>=document.getElementById('player').getBoundingClientRect().bottom-1;
 },{timeout:6000},last);
 const overflow=await page.evaluate(()=>{document.querySelector('video').pause();return document.documentElement.scrollWidth-innerWidth});
 if(overflow)throw Error('Listening page overflow '+key);
 if(key==='6.1')await page.screenshot({path:base+'/review/listen-mobile.jpg',quality:93});
}
const waiting=latest.find(r=>!r.ready)?.k;
if(waiting){
 await page.goto(url+'course.html#'+waiting);
 await page.waitForFunction(k=>document.querySelector('#notice').textContent.includes(k)&&getComputedStyle(document.querySelector('#stage')).display==='none',{},waiting);
 results.waiting=waiting;
}
for (const name of ['walk-61','intro-61','bridge']){
 await page.goto(url+'review/course-preflight/'+name+'.mp4');
 await page.waitForFunction(()=>document.querySelector('video')?.readyState>=1);
 await page.evaluate(async()=>{const v=document.querySelector('video');v.muted=true;await v.play();v.pause();if(v.videoWidth!==1920||v.videoHeight!==1080)throw Error('bad sample size')})
}
await page.goto(url+'index.html#ep-6.2');await page.waitForSelector('#screen canvas',{timeout:5000});
await page.evaluate(async()=>{const vid=document.querySelector('#screen video');await vid.play();vid.pause();if(!vid.videoWidth)throw Error('no lab video')});
results.errors=errors;
if(results.overflow||errors.length||!results.all.length)throw Error(JSON.stringify(results));
if(!sandbox)fs.writeFileSync(path.join(base,'review/course-web.json'),JSON.stringify(results,null,2));
console.log(JSON.stringify(results));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
