"""Play and seek each chapter in a disposable software-only browser on loopback."""
from screen import *
from urllib.request import urlopen,Request
import threading
sample='opening' in sys.argv
path=w/'opening' if sample else output
name='captioned.mp4' if sample else movie
check="""<script>
(async function(){
 const test=document.querySelector('video'),btns=[...document.querySelectorAll('#parts button')];
 const report=o=>fetch('/proof',{method:'POST',body:JSON.stringify(o)});
 try{
  await Promise.all([...document.images].map(i=>i.decode()));
  test.muted=true;
  await test.play();await new Promise(r=>setTimeout(r,480));test.pause();
  if(test.currentTime<=0 || test.videoWidth!==1920 || test.videoHeight!==1080)throw Error('playback');
  let times=[];
  for(const b of btns){
   await new Promise((ok,fail)=>{test.onseeked=ok;test.onerror=fail;b.click()});
   test.pause();
   if(Math.abs(test.currentTime-Number(b.dataset.at))>.35 || b.getAttribute('aria-current')!=='true')throw Error(b.dataset.name);
   times.push(test.currentTime)
  }
  if(document.documentElement.scrollWidth>innerWidth)throw Error('horizontal scroll');
  await report({width:innerWidth,duration:test.duration,times});
 }catch(err){await report({error:String(err)})}
})();
</script>"""
done=threading.Event()
proofs=[]
class Test(handler(sample)):
    def do_GET(self):
        if self.path!='/test':return super().do_GET()
        content=(path/'practice.html').read_text(encoding='utf8')
        data=content.replace('</body>',check+'</body>').encode()
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(data)));self.end_headers()
        self.wfile.write(data)
    def do_POST(self):
        if self.path!='/proof':return self.send_error(404)
        proofs.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
        self.send_response(200);self.end_headers()
        done.set()
def visit(base,width,height,snap):
    chrome=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    params=[chrome,'--headless=new','--user-data-dir='+str(w/f'proof-{width}'),'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-sync','--disable-background-networking','--disable-gpu','--no-proxy-server','--mute-audio',f'--window-size={width},{height}']
    if snap:params+=['--screenshot='+str(path/f'web-{width}.png'),'--virtual-time-budget=2500','--run-all-compositor-stages-before-draw']
    with (w/'preview.log').open('ab') as log:
        proc=subprocess.Popen(params+[base+('/' if snap else '/test')],stdout=log,stderr=log)
        try:
            if snap:assert proc.wait(90)==0
            else:
                if not done.wait(110):raise TimeoutError('browser')
                print(proofs[-1],flush=True)
                assert 'error' not in proofs[-1] and len(proofs[-1]['times'])==(2 if sample else 12)
                done.clear()
        finally:
            if proc.poll() is None:proc.terminate()
            proc.wait(20)
with ThreadingHTTPServer(('127.0.0.1',0),Test) as server:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url='http://127.0.0.1:'+str(server.server_port)
    with urlopen(Request(url+'/'+name,headers={'Range':'bytes=103-930'})) as resp,(path/name).open('rb') as f:
        f.seek(103)
        assert resp.status==206 and resp.read()==f.read(828)
    for width,height in [(1380,924),(485,887)]:
        if 'quick' not in sys.argv:visit(url,width,height,True)
        visit(url,width,height,False)
    server.shutdown()
(path/'playback-check.json').write_text(json.dumps(proofs,indent=2))
