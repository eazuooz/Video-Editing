"""Film the supplied project at a fixed 60 Hz with a silent track, without changing its game files."""
from pathlib import Path
import subprocess as sp,os,time,sys,json
here=Path(__file__).resolve().parent
base=here/'local/tutorial'
repo=base/'honey'
os.chdir(repo)
assert Path('docs/Honey.html').exists()
Path('reel.html').write_text(Path('index.html').read_text().replace('src/game.js','src/reel.js'))
s=Path('src/game.js').read_text()
s=s.replace('const audio=createAudio(view.camera)','const audio=new Proxy({}, {get:()=>()=>{}})')
s=s.replace('    requestAnimationFrame(frame)','').replace('  requestAnimationFrame(frame)',r'''
  const q=new URLSearchParams(location.search)
  if(!run.practice) throw Error('not practice')
  const mode=q.get('take')
  const skill=Number(q.get('skill'))
  const delay=Number(q.get('delay'))
  const qty=Number(q.get('qty'))
  fx.charge.delay=delay
  let seed=74
  Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223)>>>0)/4294967296
  const film=document.createElement('canvas');film.width=1920;film.height=1080
  const ctx=film.getContext('2d',{alpha:false})
  for(let k=-12;k<qty;k++){
    if(k===18)controls.cast(skill,true)
    frame(1000+(k+12)*1000/60)
    if(k<0) continue
    if(!k && (canvas.width!==1920||canvas.height!==1080)) throw Error(canvas.width+'x'+canvas.height)
    ctx.fillStyle='#e1e6eb';ctx.fillRect(0,0,1920,1080);ctx.drawImage(canvas,0,0)
    const blob=await new Promise(r=>film.toBlob(r,'image/jpeg',.975))
    const u='/take/'+mode+'/'+k+'?t='+time+'&age='+(time-fx.charge.at)+'&v='+fx.charge.effect.root.visible
    const sent=await fetch(u,{method:'POST',body:blob})
    if(!sent.ok)throw Error('write failed')
  }
''').replace('  console.error(error)',"  fetch('/failure',{method:'POST',body:String(error.stack||error)})")
Path('src/reel.js').write_text(s)
c=Path('src/camera.js').read_text().replace('const w=innerWidth,h=innerHeight','const w=1920,h=1080').replace('Math.min(devicePixelRatio,2,Math.sqrt(2600000/(w*h)))','1')
Path('src/reel.js').write_text(s.replace('./camera.js','./lens.js'))
Path('src/lens.js').write_text(c)
Path('film.mjs').write_text(r'''
import {createServer} from "vite"
import fs from "node:fs"
const server=await createServer({server:{host:'127.0.0.1',port:9416,strictPort:true},plugins:[{name:'capture',configureServer(s){
  s.middlewares.use((req,res,next)=>{
   const u=new URL(req.url,'http://localhost')
   const m=u.pathname.match(/^\/take\/(original|instant|sweep|claw|strike)\/(\d{1,3})$/)
   if(req.method!='POST'||(!m&&u.pathname!='/failure'))return next()
   if(req.headers.origin!=='http://127.0.0.1:9416'){res.writeHead(403);res.end();return}
   const parts=[];req.on('data',x=>parts.push(x));req.on('end',()=>{
     if(!m){fs.writeFileSync('../failure',Buffer.concat(parts))}
     else {
       const dir='../'+m[1]
       fs.writeFileSync(dir+'/'+m[2].padStart(3,'0')+'.jpg',Buffer.concat(parts))
       fs.appendFileSync(dir+'/time.txt',m[2]+' '+u.search+'\n')
     }
     res.end('ok')
   })
  })
}}]});await server.listen();console.log('film ready')
''')
with open(base/'renderer.log','w') as log:
 server=sp.Popen(['node','film.mjs'],stdout=log,stderr=log)
 try:
  time.sleep(2)
  if server.poll()!=None: raise RuntimeError('renderer')
  for name,key,delay,n in [('original',3,.32,180),('instant',3,0,180),('sweep',1,.32,110),('strike',2,.32,115),('claw',4,.32,210)]:
   if sys.argv[1:] and name not in sys.argv[1:]: continue
   folder=base/name
   folder.mkdir(exist_ok=True)
   last=folder/f'{n-1:03}.jpg'
   if last.exists(): continue
   (base/'failure').unlink(missing_ok=True)
   command=[r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless=new','--no-first-run','--no-default-browser-check','--no-proxy-server','--disable-background-networking','--disable-extensions','--disable-sync','--user-data-dir='+str(base/'tmp'/('film-'+name)),'--window-size=1920,1080','--ignore-gpu-blocklist','--enable-unsafe-swiftshader',f'http://127.0.0.1:9416/reel.html?practice=1&take={name}&skill={key}&delay={delay}&qty={n}']
   player=sp.Popen(command,stdout=log,stderr=log)
   try:
    for j in range(450):
     if (base/'failure').exists(): raise RuntimeError((base/'failure').read_text())
     if last.exists():break
     time.sleep(1)
    assert last.exists()
    print(name,'done',flush=True)
   finally:
    if player.poll()==None:player.terminate();player.wait()
 finally:server.terminate();server.wait()
