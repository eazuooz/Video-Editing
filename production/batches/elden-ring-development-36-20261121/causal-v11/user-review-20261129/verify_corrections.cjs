// Local code/data checks only. No browser, network, playback or UI rendering.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert'),crypto=require('crypto');
const root='C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11';
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const dataText=html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const data=JSON.parse(dataText),code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
assert.deepStrictEqual(data,JSON.parse(fs.readFileSync(path.join(root,'manifest.json'),'utf8')));
assert.deepStrictEqual(data.order,Array.from({length:36},(_,i)=>String(i+1).padStart(2,'0')));
let smallFiles=0,mediaFiles=0,contexts=0;
for(const r of data.episodes){
 assert(r.beats.length>=5);assert(r.gameSeconds===r.unitySeconds);
 assert(r.humanApproval===false&&r.humanListening===false);
 let end=0;for(const c of r.beats){assert(Math.abs(c.start-end)<.02);assert(c.end>c.start);end=c.end;}
 assert(Math.abs(end-r.media.seconds)<.04);
 for(const f of [...Object.values(r.files),...r.technical.independentContexts.map(x=>x.file)]){
  const p=path.resolve(root,f.path);assert(p.startsWith(path.resolve(root)+path.sep));assert(fs.statSync(p).isFile());
  if(f.bytes)assert.strictEqual(fs.statSync(p).size,f.bytes);
  if(p.endsWith('.mp4')){mediaFiles++;continue;}
  assert.strictEqual(crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),f.sha256);smallFiles++;
 }
 contexts+=r.technical.independentContexts.length;
 assert(r.footage.length>0&&r.footage.every(f=>/^https?:/.test(f.url)));
}
let storage={},noteExports=[];
function setup(hash=''){
 const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
 const elements=Object.fromEntries(ids.map(id=>[id,{id,textContent:'',innerHTML:'',value:'',checked:false,disabled:false,style:{},focus(){}}]));
 elements.data.textContent=dataText;elements.flavor.value='captioned';elements.language.value='ko';
 const checks=['causal','demo','audio','caption'].map(x=>({dataset:{check:x},checked:false}));
 Object.assign(elements.video,{currentTime:0,duration:100,paused:true,load(){this.currentTime=0;},pause(){this.paused=true},play(){this.paused=false;return Promise.resolve()}});
 const document={getElementById:id=>{assert(elements[id],id);return elements[id]},querySelectorAll:s=>{
  if(s==='[data-check]')return checks;
  const field=s==='[data-index]'?'index':'seek';
  return Object.values(elements).flatMap(e=>[...e.innerHTML.matchAll(new RegExp('data-'+field+'="([^"]+)"','g'))].map(m=>({dataset:{[field]:m[1]}})));
 },createElement:()=>({click(){noteExports.push({href:this.href,download:this.download})}})};
 const sandbox={document,localStorage:{getItem:k=>storage[k]||null,setItem:(k,v)=>storage[k]=v},location:{hash},history:{replaceState(a,b,h){sandbox.location.hash=h}},Blob,URL:{createObjectURL:()=> 'blob:unit-test',revokeObjectURL(){}},setTimeout:f=>f(),Date};
 const ctx=vm.createContext(sandbox);vm.runInContext(code,ctx,{timeout:10000});
 return {e:elements,checks,ctx,sandbox,run:s=>vm.runInContext(s,ctx,{timeout:10000})};
}
let t=setup();assert(t.e.title.textContent.startsWith('01.'));assert(t.e.prev.disabled);
for(let i=0;i<36;i++){t.run(`select(${i})`);assert(t.e.title.textContent.startsWith(data.episodes[i].id+'.'));assert(t.e.video.src===data.episodes[i].files.captioned.path);}
assert(t.e.next.disabled);t.e.prev.onclick();assert(t.e.title.textContent.startsWith('35.'));
t.e.search.value='28';t.e.search.oninput();assert(t.e.episodeList.innerHTML.includes('28'));t.e.search.value='no-such-title';t.e.search.oninput();assert(t.e.empty.style.display==='block');
t.run('select(27)');t.e.video.currentTime=12.5;t.e.video.paused=false;t.e.flavor.value='clean';t.e.flavor.onchange();t.e.video.onloadedmetadata();assert(t.e.video.src==='28/clean.mp4');assert(t.e.video.currentTime===12.5&&!t.e.video.paused);
t.e.note.value='test-only note';t.e.note.oninput();t.e.issue.onclick();assert(t.run('record().status')==='issue');t.e.video.currentTime=15;t.e.stamp.onclick();assert(t.e.note.value.includes('[0:15]'));
t.e.export.onclick();assert(noteExports.at(-1).download==='elden-ring-36-v11-review-notes.json');
let reload=setup('#28');assert(reload.e.note.value.includes('test-only note'));assert(reload.run('record().status')==='issue');
reload.e.video.onended();assert(reload.e.title.textContent.startsWith('28.'));reload.e.auto.checked=true;reload.e.video.onended();assert(reload.e.title.textContent.startsWith('29.'));assert(reload.run('record().status')==='pending');
// A pending flavor load must not seek a newly selected episode to the prior time.
reload.e.video.currentTime=20;reload.e.flavor.value='clean';reload.e.flavor.onchange();reload.e.next.onclick();assert(reload.e.video.onloadedmetadata===null);
storage={'yamyam-elden36-causal-reference-v11-review':'null'};assert(setup().e.title.textContent.startsWith('01.'));
const changed=['02','03','05','06'];
for(const id of changed){const row=data.episodes.find(r=>r.id===id);assert(row.files.captioned.path.includes('/revisions/'));assert(row.visualSampleReview.changedPictureSamplesReviewed);}
const six=data.episodes.find(r=>r.id==='06');assert(six.beats.length===7);assert(Math.abs(six.developerExampleSeconds-1036/60)<1e-9);assert(six.narrationKo.length===5);assert(six.technical.independentContexts.length===3);
assert(data.episodes[1].title==='엘든 링이 안개 계산을 줄이고도 거리감을 살린 방법');assert(data.episodes[4].title==='엘든 링이 첫 화면에서 나무보다 건물을 먼저 보여주는 이유');
let sixUi=setup('#06');assert(sixUi.e.video.src===six.files.captioned.path);assert(sixUi.e.meta.textContent.includes('젤다 프로토타입 17.3초'));assert(sixUi.e.qa.innerHTML.includes('발음 재확인 문맥 3건'));
const out={pageSha256:crypto.createHash('sha256').update(html).digest('hex'),episodes:36,mediaPathsAndSizesChecked:mediaFiles,smallFileHashesChecked:smallFiles,independentContexts:contexts,codeLogicChecks:['initial selection','all36 selection','previous/next bounds','search/empty state','clean switch preserves time','notes isolated save/reload/export','timestamp insertion','auto advance opt-in','no automatic approval','stale media callback cleared','null storage fallback'],actualBrowserUiVerified:false,actualBrowserPlaybackVerified:false,limitation:'Browser tool rejected file:// by URL protocol policy. No workaround browser/server used. Tests run with isolated mocked document/media/storage, no production review-state changes.',humanReviewStateChanged:false};
fs.writeFileSync(path.join(__dirname,'pc-review-code-validation-v2.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out,null,2));
