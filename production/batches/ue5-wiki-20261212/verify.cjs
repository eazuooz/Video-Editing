// Local generated site test, only fresh temporary profile and local media.
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const pup=require('../../../motion-canvas/node_modules/puppeteer');
const base='D:/YamyamProduction/ue5-wiki/v1';
(async()=>{
const browser=await pup.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-gpu','--no-first-run','--disable-background-networking','--mute-audio'],userDataDir:fs.mkdtempSync(path.join(base,'temp','board-browser-'))});
try{
const page=await browser.newPage();
const faults=[],aborted=[];page.on('pageerror',e=>faults.push(e.message));page.on('requestfailed',r=>{let err=r.failure()?.errorText;let dst=err==='net::ERR_ABORTED'&&r.resourceType()==='media'?aborted:faults;dst.push([r.url().split('/').pop(),err])});
await page.setViewport({width:1320,height:940});
await page.goto(pathToFileURL(path.join(base,'index.html')).href,{waitUntil:'load',timeout:18000});
await page.waitForSelector('nav .sel',{timeout:5000});
await page.screenshot({path:base+'/review/desktop.jpg',quality:86});
const stats=await page.evaluate(async()=>{
 const res={pages:document.querySelectorAll('tbody tr').length,episodes:episodes.length,shots:0,previews:0,frames:0,mockups:0};
 for(const ep of episodes){
  if(cur.key!==ep.key)openEpisode(ep.key,false);
  if(cur.key!==ep.key)throw Error(ep.key);
  for(const [n,s] of cur.scenes.entries()){
   if(n!==0)show(n);
   if($('ko').innerText!==s.ko||$('en').textContent!==s.en||!$('select').value||Number($('select').value)!==n)throw Error(ep.key+' '+n);
   let img=document.querySelector('#screen img');if(img){await img.decode();if(!img.naturalWidth)throw Error(img.src);res.frames++;if(s.layout){if(img.naturalWidth!==1920||img.naturalHeight!==1080||!$('src').href.endsWith(s.path))throw Error('layout');res.mockups++;}}
   const v=document.querySelector('#screen video');if(v){await v.play();if(!v.videoWidth)throw Error(v.src);v.pause();let mid=v.duration/2;await new Promise((ok,no)=>{v.onseeked=ok;v.onerror=no;v.currentTime=mid});if(v.error||v.readyState<2||Math.abs(v.currentTime-mid)>.1)throw Error('seek '+v.src);res.previews++;}
   res.shots++;
  }
 }
 document.getElementById('filter').click();res.filtered=document.querySelectorAll('tr:not([hidden]) td.num').length; document.getElementById('filter').click();openEpisode('6.1',false);return res
});
const pairs=await page.evaluate(async()=>{
 const files=[...document.querySelectorAll('a')].map(x=>x.href).filter(x=>/6\.1-(wiki-cut|assembly)\/6\.1\.(captioned|clean)\.mp4$/.test(x));
 const rows=[];
 for(const file of files){
   const vid=document.createElement('video');vid.muted=true;vid.src=file;document.body.append(vid);await vid.play();vid.pause();
   if(vid.videoWidth!==1920||vid.videoHeight!==1080||Math.abs(vid.duration-323.2)>.05)throw Error('unexpected metadata');
   for(const t of [.5,163.8,321.8]){
     await new Promise((ok,no)=>{vid.onseeked=ok;vid.onerror=no;vid.currentTime=t});
     if(vid.error||vid.readyState<2||Math.abs(vid.currentTime-t)>.05)throw Error('full video seek');
   }
   rows.push([file.split('/').pop(),vid.duration,vid.videoWidth,vid.videoHeight]);vid.remove()
 }
 return rows
});
if(pairs.length!==0&&pairs.length!==2)throw Error('missing video counterpart');
if(fs.existsSync(base+'/work/ue-native-v1/clips/6.2-47.json')){
 await page.evaluate(async()=>{
  openEpisode('6.2',false);
  const v=document.querySelector('#screen video');
  if(!v.src.endsWith('/clips/6.2-47.mp4')||$('lab').hidden)throw Error('rotation source');
  $('slow').click();if(v.playbackRate!==.5)throw Error('speed');
  await v.play();v.pause();v.currentTime=.5;
 });
 await page.waitForFunction(()=>document.querySelector('canvas')?.dataset.frame==='30');
 await page.locator('#screen').wait();
 const box=await page.$('#screen');await box.screenshot({path:base+'/review/roll.jpg',quality:94});
 await page.evaluate(()=>{document.querySelector('#screen video').currentTime=3.5});
 await page.waitForFunction(()=>document.querySelector('canvas')?.dataset.frame==='210');
 await box.screenshot({path:base+'/review/camera.jpg',quality:94});
 stats.rotationGuide=true;
}
if(fs.existsSync(base+'/review/6.1-assembly/verification.json')){
 if(pairs.length!==2)throw Error('missing 6.1 review');
 stats.sceneSeeks=await page.evaluate(async rows=>{
  openEpisode('6.1',false);
  for(const row of rows){
   const i=row.scene-1;
   show(i);if($('watch').hidden)throw Error('no play button');
   $('jump').click();
   const v=document.querySelector('#screen video');v.muted=true;
   await v.play();v.pause();
   if(v.error||v.readyState<2||Math.abs(v.currentTime-row.start/60)>.25||shot!==i||$('ko').textContent!==cur.scenes[i].ko)throw Error('scene seek '+i);
   if(i===0){
    await new Promise((ok,no)=>{v.onseeked=ok;v.onerror=no;v.currentTime=246.2});
    v.dispatchEvent(new Event('timeupdate'));if(shot!==23||$('select').value!=='23')throw Error('script sync');
   }
   $('back').click();if(v.isConnected||!$('back').hidden)throw Error('source mode');
  }
  openEpisode('6.2',false);if(!$('watch').hidden)throw Error('wrong lecture');
  return rows.length;
 },JSON.parse(fs.readFileSync(base+'/review/6.1-assembly/timeline.json','utf8')));
}
await page.setViewport({width:375,height:812,isMobile:true,deviceScaleFactor:1});await page.evaluate(()=>{window.scrollTo(0,0);openEpisode('6.1',true)});
await page.screenshot({path:base+'/review/mobile.jpg',quality:92});
stats.mobileOverflow=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
await page.waitForFunction(()=>document.querySelector('video').readyState>=1);const sample=await page.evaluate(async()=>{let l=document.querySelector('.sample');if(!l)return null;let v=document.createElement('video');v.muted=true;v.src=l.href;document.body.append(v);await v.play();const res=[v.videoWidth,v.videoHeight,v.duration];v.pause();return res});
const placement=await page.evaluate(async()=>{const l=document.querySelector('a.placement');if(!l)return null;let v=document.createElement('video');v.muted=true;v.src=l.href;document.body.append(v);await v.play();v.pause();return [v.videoWidth,v.videoHeight,v.duration]});if(placement&&(placement[0]!==1920||placement[1]!==1080||placement[2]<45))throw Error('placement preview');console.log({stats,faults,sample,placement,pairs});if(faults.length||stats.pages!==21||stats.episodes!==14||stats.shots!==372||stats.filtered!==14||stats.mobileOverflow!==0)throw Error('verify site');
fs.writeFileSync(base+'/review/site-check.json',JSON.stringify({stats,faults,aborted,sample,placement,pairs},null,2))
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
