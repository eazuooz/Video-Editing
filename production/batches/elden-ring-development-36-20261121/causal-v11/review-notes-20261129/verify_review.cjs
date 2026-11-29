// Code/data validation in an isolated mock DOM. This does not claim browser playback.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert'),crypto=require('crypto');
const root='C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11';
const preflight=process.argv.includes('--preflight'),req=JSON.parse(fs.readFileSync(path.join(__dirname,'plan.json'),'utf8'));
let html=fs.readFileSync(preflight?path.join(__dirname,'pc-review-template.html'):path.join(root,'index.html'),'utf8');
let fixture;
if(preflight){
 fixture=JSON.parse(fs.readFileSync(path.join(root,'manifest.json'),'utf8'));fixture.episodes=fixture.episodes.filter(e=>e.id!=='31');
 fixture.count=fixture.renderedCount=35;fixture.order=fixture.episodes.map(e=>e.id);
 for(const e of fixture.episodes)if(req.requests[e.id])e.savedFeedback={note:req.requests[e.id].note,resolution:'수정 내용 확인용 테스트',newVersionApproved:false};
 html=html.replace('__REVIEW_DATA__',JSON.stringify(fixture).replaceAll('</','<\\/'));
}
const dataText=html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const data=JSON.parse(dataText),code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
assert.deepStrictEqual(data.order,Array.from({length:36},(_,i)=>String(i+1).padStart(2,'0')).filter(n=>n!=='31'));
let storage={},noteExports=[];
function setup(hash=''){
 const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
 const e=Object.fromEntries(ids.map(id=>[id,{id,textContent:'',innerHTML:'',value:'',checked:false,disabled:false,style:{},focus(){}}]));
 e.data.textContent=dataText;e.flavor.value='captioned';e.language.value='ko';
 const checks=['causal','demo','audio','caption'].map(x=>({dataset:{check:x},checked:false}));
 Object.assign(e.video,{currentTime:0,duration:100,paused:true,load(){this.currentTime=0},pause(){this.paused=true},play(){this.paused=false;return Promise.resolve()}});
 const document={getElementById:id=>{assert(e[id],id);return e[id]},querySelectorAll:s=>{
  if(s==='[data-check]')return checks;
  const field=s==='[data-index]'?'index':'seek';return Object.values(e).flatMap(x=>[...x.innerHTML.matchAll(new RegExp('data-'+field+'="([^"]+)"','g'))].map(m=>({dataset:{[field]:m[1]}})));
 },createElement:()=>({click(){noteExports.push({href:this.href,download:this.download})}})};
 const sandbox={document,localStorage:{getItem:k=>storage[k]||null,setItem:(k,v)=>storage[k]=v},location:{hash},history:{replaceState(a,b,h){sandbox.location.hash=h}},Blob,URL:{createObjectURL:()=> 'blob:isolated-test',revokeObjectURL(){}},setTimeout:f=>f(),Date};
 const ctx=vm.createContext(sandbox);vm.runInContext(code,ctx,{timeout:10000});return {e,checks,run:s=>vm.runInContext(s,ctx,{timeout:10000})};
}
let t=setup();assert(t.e.prev.disabled);
for(let i=0;i<35;i++){t.run(`select(${i})`);assert(t.e.title.textContent.startsWith(data.episodes[i].id+'.'));assert(t.e.video.src===data.episodes[i].files.captioned.path);}
assert(t.e.next.disabled);t=setup('#30');t.e.next.onclick();assert(t.e.title.textContent.startsWith('32.'));t.e.prev.onclick();assert(t.e.title.textContent.startsWith('30.'));
t=setup('#28');assert(t.e.savedFeedback.textContent.includes(req.requests['28'].note)||t.e.savedFeedback.innerHTML.includes(req.requests['28'].note.trim()));
assert(t.run('record().status')==='pending');t.e.video.currentTime=12.5;t.e.video.paused=false;t.e.flavor.value='clean';t.e.flavor.onchange();t.e.video.onloadedmetadata();
assert(t.e.video.src===data.episodes.find(r=>r.id==='28').files.clean.path);assert(t.e.video.currentTime===12.5&&!t.e.video.paused);
t.e.note.value='isolated test note';t.e.note.oninput();t.e.issue.onclick();assert(t.run('record().status')==='issue');t.e.export.onclick();assert(noteExports.length===1);
t=setup('#28');assert(t.e.note.value==='isolated test note');t.e.video.onended();assert(t.e.title.textContent.startsWith('28.'));t.e.auto.checked=true;t.e.video.onended();assert(t.e.title.textContent.startsWith('29.'));assert(t.run('record().status')==='pending');
t.e.search.value='no-such-title';t.e.search.oninput();assert(t.e.empty.style.display==='block');
// A prior file's saved approval cannot approve a changed video identity.
const storageKey='yamyam-elden36-causal-reference-v11-review';storage[storageKey]=JSON.stringify({'19':{status:'approved',sha256:'old-file',note:'old'}});
t=setup('#19');assert(t.run('record().status')==='pending');
const six=data.episodes.find(r=>r.id==='06');assert(six.beats.length===7&&six.narrationKo.length===5);t=setup('#06');assert(t.e.meta.textContent.includes('젤다 프로토타입 17.3초'));
let hashes=0;
if(!preflight){
 assert.deepStrictEqual(data,JSON.parse(fs.readFileSync(path.join(root,'manifest.json'),'utf8')));
 for(const e of data.episodes){
  assert(e.humanApproval===false);assert(e.gameSeconds===e.unitySeconds);
  for(const f of [...Object.values(e.files),...e.technical.independentContexts.map(x=>x.file)]){
   const p=path.resolve(root,f.path);assert(p.startsWith(path.resolve(root)+path.sep));assert(fs.statSync(p).isFile());
   if(f.bytes)assert.strictEqual(fs.statSync(p).size,f.bytes);
   assert.strictEqual(crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),f.sha256);hashes++;
  }
  if(req.titleOnly.concat(req.contentRevision).includes(e.id)){
   assert(e.savedFeedback.note===req.requests[e.id].note);assert(e.savedFeedback.newVersionApproved===false);
   if(e.revisionPending){assert(data.pendingRevisions.includes(e.id));assert(e.savedFeedback.resolution.includes('수정 전 버전'));}
   else assert(e.files.captioned.path.includes('/revisions/'));
  }
 }
}
const out={preflight,episodes:35,hashesChecked:hashes,selectionAndNavigation:true,removed31Skipped:true,notesPersistAndExport:true,oldApprovalNotTransferred:true,feedbackVisible:true,priorSixMetadataRetained:true,actualBrowserPlaybackVerified:false,humanReviewStateChanged:false};
fs.writeFileSync(path.join(__dirname,preflight?'review-code-preflight.json':'review-code-validation.json'),JSON.stringify(out,null,2)+'\n');console.log(out);
