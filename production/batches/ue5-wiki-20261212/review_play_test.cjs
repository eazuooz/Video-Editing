/* Exercise the actual offline player and the loopback server against the exact delivery files. */
const puppeteer=require('../../../motion-canvas/node_modules/puppeteer');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const base='D:/YamyamProduction/ue5-wiki/v1',A=path.join(base,'review','three-pass-20261229');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));
const data=read(path.join(base,'status.json')), host='http://127.0.0.1:9395/',smoke=process.argv.includes('smoke');
const result={started:new Date().toISOString(),errors:[],lessons:{},files:0};
const save=name=>fs.writeFileSync(path.join(A,name+'.json'),JSON.stringify(result,null,2));
async function files(r){
  const folder=path.join(base,'delivery',r.k);
  const d=read(path.join(folder,'delivery.json')),hashes={},sizes={};
  assert.equal(r.hash,d.files[r.k+'.captioned.mp4'].sha256.slice(0,16));
  for(const [n,desc] of Object.entries(d.files)){
    const file=path.join(folder,n),url=host+'delivery/'+r.k+'/'+n;
    const size=fs.statSync(file).size;
    const h=await fetch(url,{method:'HEAD'});
    assert.equal(h.status,200);assert.equal(+h.headers.get('content-length'),size);
    if(n.endsWith('.mp4')){
      const fd=fs.openSync(file,'r');
      try{
        for(const start of [0,Math.floor(size/2),size-512]){
          const response=await fetch(url,{headers:{Range:'bytes='+start+'-'+(start+511)}});
          assert.equal(response.status,206);assert.equal(response.headers.get('content-range'),'bytes '+start+'-'+(start+511)+'/'+size);
          const buf=Buffer.alloc(512);
          assert.equal(fs.readSync(fd,buf,0,512,start),512);
          assert.deepEqual(Buffer.from(await response.arrayBuffer()),buf);
        }
      }finally{fs.closeSync(fd)}
    }else{
      const s=await fetch(url);assert.equal(s.status,200);
      assert.deepEqual(Buffer.from(await s.arrayBuffer()),fs.readFileSync(file));
    }
    sizes[n]=size;hashes[n]=desc.sha256;result.files++;
  }
  return {hashes,sizes}
}
async function verify(page){
  await page.setViewport({width:1440,height:980,deviceScaleFactor:1});
  await page.goto(host,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>document.querySelectorAll('.lesson').length===24&&v.readyState>=1);
  assert.equal(await page.evaluate(()=>D.updated),data.updated);
  assert.equal(await page.evaluate(()=>document.querySelectorAll('h3.group').length),7);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  await page.screenshot({path:path.join(A,'desktop.jpg'),quality:87});
  result.desktop=true;
  await page.select('#filter','media');
  assert.equal(await page.$$eval('.lesson',x=>x.length),5);
  await page.select('#filter','subs');
  assert.equal(await page.$$eval('.lesson',x=>x.length),data.rows.filter(r=>r.edits).length);
  await page.select('#filter','all');
  await page.type('#query','Hidden in Game');
  assert.ok(await page.$('.lesson[data-key="7.3"]'));
  await page.evaluate(()=>$('current').click());
  await page.select('#speed','.9');
  for(const [index,r] of data.rows.entries()){
    if(smoke&&!['1.1','4.3','7.4'].includes(r.k))continue;
    console.log(r.k,'starting');
    const scan=await files(r),focus=r.scenes[r.focus-1][0];
    const lesson=await page.evaluate(async(idx,row)=>{
      const sleep=n=>new Promise(resolve=>setTimeout(resolve,n));
      async function frame(label,valid){
        const start=Date.now();
        while(!valid()){
          if(v.error||Date.now()-start>30000)throw Error([label,v.currentSrc,v.currentTime,v.readyState,v.paused,v.error?.message].join(' '));
          await sleep(30);
        }
      }
      const show=(type,t)=>i===idx&&v.currentSrc.includes('/'+row.k+'.'+type+'.mp4')&&v.readyState>=2&&!v.seeking&&v.currentTime>=t-.025&&v.videoWidth===1920&&v.videoHeight===1080;
      if(mode!=='captioned')$('cap').click();
      document.querySelector('.lesson[data-key="'+row.k+'"]').click();
      await frame('open',()=>show('captioned',.09)&&!v.paused);
      if(Math.abs(v.duration-row.seconds)>.06||$('scenes').children.length!==row.n||$('topic').textContent!==row.title||$('error').hidden===false||Math.abs(v.playbackRate-.9)>.001)throw Error('metadata or speed '+row.k);
      const t=row.scenes[row.focus-1][0];
      $('seek').click();
      await frame('jump',()=>show('captioned',t+.16)&&Math.abs(v.currentTime-t)<3);
      const point=v.currentTime;
      v.pause();
      $('clean').click();
      await frame('switch',()=>show('clean',point)&&Math.abs(v.currentTime-point)<.08&&v.paused);
      const mid=row.scenes[Math.floor(row.n/2)][0];
      $('scenes').children[Math.floor(row.n/2)].click();
      await frame('clean',()=>show('clean',mid+.12)&&Math.abs(v.currentTime-mid)<3&&!v.paused);
      $('cap').click();
      await frame('return',()=>show('captioned',mid+.19)&&Math.abs(v.currentTime-mid)<4&&!v.paused);
      v.currentTime=v.duration-10.69;
      await frame('closing',()=>show('captioned',v.duration-10.6));
      v.currentTime=v.duration-.23;
      const last=idx===rows.length-1;
      await frame('auto',()=>last?(i===idx&&v.ended&&$('next').disabled):(i===idx+1&&!v.paused&&v.readyState>=2&&v.currentTime>.04&&v.currentSrc.includes('/'+rows[i].k+'.captioned.mp4')));
      v.pause();
      if(Math.abs(v.playbackRate-.9)>.001)throw Error('speed change '+row.k);
      return {scene:row.focus,point,mid,switch:true,speed:v.playbackRate,end:last?'stopped':rows[i].k};
    },index,r);
    assert.ok(Math.abs(lesson.point-focus)<3);
    result.lessons[r.k]={...scan,...lesson};
    save(smoke?'smoke-progress':'browser-progress');
    console.log(r.k,'verified',lesson.end);
  }
  await page.setViewport({width:375,height:834,deviceScaleFactor:1});
  const offline=pathToFileURL(path.join(base,'index.html')).href+'#5.2';
  await page.goto(offline,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>document.querySelector('#topic')?.textContent.startsWith('5.2')&&v.readyState>=1);
  assert.equal(await page.evaluate(()=>v.playbackRate),1);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  await page.screenshot({path:path.join(A,'mobile.jpg'),quality:89});
  result.mobile=true;
  await page.click('#seek');
  await page.waitForFunction(()=>v.readyState>=2&&!v.paused&&v.currentTime>rows[i].scenes[1][0]+.12&&v.videoWidth===1920);
  await page.click('#clean');
  await page.waitForFunction(()=>v.currentSrc.includes('5.2.clean.mp4')&&v.readyState>=2&&!v.paused&&v.currentTime>10);
  await page.evaluate(()=>v.pause());
  await page.goto(pathToFileURL(path.join(base,'course.html')).href+'#4.3@437.65',{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>v.readyState>=2&&v.currentSrc.includes('4.3.captioned.mp4')&&Math.abs(v.currentTime-437.65)<.05)
    .catch(async e=>{console.log(await page.evaluate(()=>[location.href,v.currentSrc,v.currentTime,v.readyState,i,mode]));throw e});
  result.offline=true;
  assert.deepEqual(result.errors,[]);
}
(async()=>{
  assert.equal(data.rows.length,24);
  const browser=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
    args:['--disable-gpu','--disable-background-networking','--mute-audio','--autoplay-policy=no-user-gesture-required']});
  try{
    const page=await browser.newPage();
    page.on('pageerror',e=>result.errors.push(e.message));
    page.on('response',r=>{if(r.status()>=400)result.errors.push([r.status(),r.url()])});
    await verify(page);
    result.finished=new Date().toISOString();
    save(smoke?'smoke':'web');console.log('Passed',Object.keys(result.lessons).length,'lessons',result.files,'files');
  }catch(e){result.errors.push(String(e));save('browser-error');throw e}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
