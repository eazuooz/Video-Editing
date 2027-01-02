"""Run playback and practice controls in a disposable headless software browser."""
from review import Review,work,output,part,ThreadingHTTPServer
from pathlib import Path
import time,json,threading,subprocess,sys
preview='sample' in sys.argv
check=r"""
(async()=>{
 try{
  async function readyVideo(){
   if(movie.readyState<1)await new Promise((ok,fail)=>{movie.onloadedmetadata=ok;movie.onerror=fail});
   movie.muted=true;
   await movie.play();await new Promise(r=>setTimeout(r,450));movie.pause();
   if(movie.currentTime<=0||movie.videoWidth!=1920||movie.videoHeight!=1080)throw Error('video');
  }
  if(location.pathname!='/lab')await readyVideo();
  for(let i=0;i<6;i++){
   document.querySelectorAll('#tabs button')[i].click();
   for(const value of [0,slider.max,Math.round(slider.max/2)]){
    slider.value=value;slider.dispatchEvent(new Event('input'));
    await Promise.all([$('leftPic').decode(),$('rightPic').decode()])
   }
  }
  document.querySelectorAll('#tabs button')[1].click();
  $('play').click();await new Promise(r=>setTimeout(r,180));$('play').click();
  if(slider.value==25)throw Error('animation');
  $('reset').click();if(slider.value!=0)throw Error('reset');
  const width=document.documentElement.scrollWidth;
  if(width>innerWidth||document.querySelectorAll('.copyrow').length!=7)throw Error('width '+width);
  let tested=0;
  if(location.pathname!='/lab'&&!IS_SAMPLE){
   if(chapters.length!==13||$('chapters').children.length!==chapters.length)throw Error('chapter count');
   for(const [i,chapter] of chapters.entries()){
    const e=$('chapters').children[i];
    await new Promise((ok,fail)=>{movie.onseeked=ok;movie.onerror=fail;e.click()});
    movie.pause();
    if(Math.abs(movie.currentTime-chapter.at)>.35||e.getAttribute('aria-current')!=='true')throw Error('chapter '+i);
    tested++;
   }
  }
  await fetch('/results',{method:'POST',body:JSON.stringify({width,video:movie.duration,at:movie.currentTime,exercises:6,entries:$('chapters').children.length,tested,success:true})});
 } catch(e){await fetch('/results',{method:'POST',body:String(e.stack||e)})}
})();
"""
class Test(Review):
    def do_GET(self):
        if self.path in ('/test','/lab','/wide','/compact'):
            buf=(work/'inspect.html' if preview else output/'practice.html').read_bytes()
            if self.path in ('/test','/lab'):
                test=check.replace('IS_SAMPLE','true' if preview else 'false')
                buf=buf.replace(b'</body>',b'<script>'+test.encode()+b'</script></body>')
            else:
                js="select(1);$('film').hidden=true;document.querySelector('header').remove();" if self.path=='/compact' else ''
                buf=buf.replace(b'</body>',b'<script>'+js.encode()+b'</script></body>')
            self.send_response(200);self.send_header('Content-Type','text/html; charset=UTF-8');self.send_header('Content-Length',str(len(buf)));self.end_headers()
            self.wfile.write(buf)
        elif preview and self.path.endswith('.mp4'):
            self.send_response(200);self.send_header('Content-Type','video/mp4')
            buf=next((work/'edit').glob('shot-hook-*.mp4')).read_bytes()
            self.send_header('Content-Length',str(len(buf)));self.end_headers();self.wfile.write(buf)
        else:return super().do_GET()
    def do_POST(self):
        if self.path!='/results':return self.send_error(404)
        evidence.append(self.rfile.read(int(self.headers['Content-Length'])).decode())
        self.send_response(200);self.end_headers()
        done.set()
def browser(dim,path):
    w,h=dim
    params=[r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless=new','--user-data-dir='+str(work/f'checks-{path}'),'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-sync','--disable-background-networking','--disable-gpu','--no-proxy-server','--mute-audio','--window-size='+str(w)+','+str(h)]
    if path in ('wide','compact'):params+=['--screenshot='+str(work/(path+'.png')),'--virtual-time-budget=2400','--run-all-compositor-stages-before-draw']
    with (work/'browser.log').open('ab') as log:
        proc=subprocess.Popen(params+['http://127.0.0.1:'+str(server.server_port)+'/'+path],stdout=log,stderr=log)
        try:
            if path in ('wide','compact'):
                assert proc.wait(60)==0
            else:
                if not done.wait(45):raise RuntimeError('browser timeout')
                print(evidence[-1],flush=True)
                assert json.loads(evidence[-1])['success']
                done.clear()
        finally:
            if proc.poll()==None:proc.terminate()
            proc.wait(20)
evidence=[];done=threading.Event()
with ThreadingHTTPServer(('127.0.0.1',0),Test) as server:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    for dim,p in [((1320,926),'wide'),((490,851),'compact'),((1320,926),'test'),((490,851),'lab')]:
        if 'quick' in sys.argv and p in ['wide','compact']:continue
        browser(dim,p)
    server.shutdown()
(work/('browser-sample.json' if preview else 'browser.json')).write_text(json.dumps([json.loads(i) for i in evidence],ensure_ascii=False))
