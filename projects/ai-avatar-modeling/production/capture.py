"""Private CPU rendering of the channel-owned FBX and the original practice rig."""
from pathlib import Path
from record import src, root, work, hh
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import subprocess, json, sys, threading, time, re, mimetypes

three=hh/'local/tutorial/honey/node_modules/three'
lofi=root/'projects/ai-3d-lofi-gaming-room/production/local/tripo/hero-walk'
files={'/hero.fbx':next(lofi.glob('*.fbx')),'/diffuse.png':next(lofi.rglob('*BaseColor.png')),
       '/rig.js':src/'rig.js','/take.js':src/'take.js'}
out=work/'actors'
out.mkdir(exist_ok=True,parents=True)
finished=threading.Event()
errors=[]
def takes():
    yield 'hero',dict(hero=True)
    yield 'portrait',dict()
    yield 'quarter',dict(angle=35)
    yield 'side',dict(angle=78)
    yield 'old',dict(blink=.5,bad=True)
    yield 'good',dict(blink=.5)
    yield 'face',dict(clay=True,angle=52)
    yield 'bump',dict(clay=True,angle=52,deform=1)
    yield 'lid',dict(zoom=True,grid=True,blink=.6)
    yield 'light',dict(errors=True)
    yield 'layers',dict(pieces=1)
    yield 'near',dict(angle=24,near=True)
    yield 'strip',dict(lock=True)
    for a in range(61):
        yield f'girl{a}',dict(hero=True,angle=a*1.5)
        yield f'turn{a}',dict(angle=a*1.5)
    for a in range(41):
        for name,d in [('blink',{}),('seam',dict(bad=True)),('mesh',dict(zoom=True,grid=True)),
                       ('apart',dict(zoom=True,grid=True,bad=True))]:
            yield f'{name}{a}',dict(d,blink=a/40)
    for a in range(36):
        angle=a*2.5
        yield f'bump{a}',dict(angle=angle,clay=True,deform=1)
        yield f'plain{a}',dict(angle=angle,clay=True)
        yield f'spread{a}',dict(pieces=a/35)
        yield f'flat{a}',dict(lock=True,angle=angle,flat=True)
        yield f'full{a}',dict(lock=True,angle=angle)
    for a in range(25):
        yield f'look{a}',dict(pieces=.1,gaze=(a-12)/12)
        yield f'oph{a}',dict(angle=a,bare=True)
        yield f'persp{a}',dict(angle=a,near=True,bare=True)
        yield f'wide{a}',dict(offset=a/24)
        yield f'fringe{a}',dict(wave=(a-12)/12,angle=18)
        yield f'dark{a}',dict(errors=True,illum=a/24)
        yield f'lit{a}',dict(illum=a/24)
    for a in [0,35]:
        yield f'low{a}',dict(brow=1,angle=a)
        yield f'high{a}',dict(brow=0,angle=a)
    for a in range(4):
        yield f'sheet{a}',dict(hero=True,angle=a*90)
    yield 'heroFlat',dict(hero=True,albedo=True)
    yield 'heroClay',dict(hero=True,clay=True)
    yield 'heroClose',dict(hero=True,head=True)
    yield 'ink',dict(illum=0)
    yield 'id',dict(mask=True,offset=1)
    yield 'idMove',dict(mask=True,offset=.5)
    yield 'id0',dict(mask=True)
    yield 'fine',dict(pieces=0,zoom=True)
    yield 'faceZoom',dict(zoom=True,blink=.5,bad=True)
    yield 'faceZoomB',dict(zoom=True,blink=.5)

def getfile(url):
    if url in files:return files[url]
    if url.startswith('/three/'):
        p=(three/url[7:]).resolve()
        if p.is_relative_to(three.resolve()) and p.suffix=='.js':return p
def sendfile(self,f):
    if f and f.is_file():
        self.serve(f.read_bytes(),'application/javascript' if f.suffix=='.js' else mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
    else:self.send_error(404)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def serve(self,data,typ='text/plain'):
        self.send_response(200)
        self.send_header('Content-Type',typ)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path=='/':
            self.serve(b'<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script><script type="module">import("/take.js").catch(e=>fetch("/err",{method:"POST",body:String(e.stack||e)}))</script>','text/html')
        elif self.path=='/list':self.serve(json.dumps(frames).encode(),'application/json')
        else:sendfile(self,getfile(self.path))
    def do_POST(self):
        b=self.rfile.read(int(self.headers['Content-Length']))
        if self.path=='/err':
            errors.append(b.decode())
            finished.set()
        elif self.path=='/done':finished.set()
        elif self.path=='/log':print(b.decode(),flush=True)
        elif self.path[1:] in frames and b.startswith(b'\x89PNG'):
            file=out/(self.path[1:]+'.png')
            file.with_suffix('.part').write_bytes(b)
            file.with_suffix('.part').replace(file)
        else: self.send_error(400);return
        self.serve(b'ok')

if __name__=='__main__':
    args=sys.argv[1:]
    if 'test' in args:frames=dict(list(takes())[:13])
    else:frames={k:v for k,v in takes() if (not args and not (out/(k+'.png')).exists()) or k in args or any(re.fullmatch(s+'[0-9]+',k) for s in args)}
    if not frames:sys.exit()
    print(len(frames),'frames',flush=True)
    with ThreadingHTTPServer(('127.0.0.1',0), Handler) as server, (work/'capture-chrome.log').open('wb') as log:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        proc=subprocess.Popen([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless=new','--no-first-run','--disable-extensions','--disable-sync','--disable-background-networking','--no-default-browser-check','--no-proxy-server','--disable-gpu','--enable-unsafe-swiftshader','--use-angle=swiftshader-webgl','--disable-background-timer-throttling','--user-data-dir='+str(work/'cpu-film'),f'http://127.0.0.1:{server.server_port}/'],stdout=log,stderr=log)
        try:
            mark=time.monotonic()
            while not finished.wait(3):
                if proc.poll()!=None or time.monotonic()-mark>1500: raise RuntimeError('capture interrupted')
            if errors:raise RuntimeError(errors[0])
            print('captured',len(frames),flush=True)
        finally:
            if proc.poll()==None:proc.terminate()
            proc.wait(timeout=12)
            server.shutdown()
