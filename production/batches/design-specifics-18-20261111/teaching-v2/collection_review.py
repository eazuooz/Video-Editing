"""Loopback review. Explicit media whitelist, no write routes or publishing."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import re,sys,json,html
from urllib.parse import urlsplit
from collection_clock import *
def index():
    data=[]
    for ep in EPISODES:
        s,w,o=route(ep);p=o/'checks.json'; ready=p.is_file()
        old=paths(ep)[1]
        t=load((w if ep in REMAIN else old)/'timeline-draft.json')
        chapters=[dict(at=v['frameRange'][0]/60,title=v['title'])for v in t['scenes'].values()]
        title=load(s/'narration.json')['title'].split(' | ',1)
        status=load(p) if ready else {}
        data.append(dict(id=ep,topic=title[0],title=title[-1],chapters=chapters,ready=ready,duration=(t['clock']['bodyFrames']+720)/60,actual=status.get('gamePercentage'),cues=status.get('manualCues')))
    return data
class Review(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_HEAD(self):self.do_GET()
    def do_GET(self):
        path=urlsplit(self.path).path
        if path in ('/','/index.html','/index.json'):
            raw=json.dumps(index(),ensure_ascii=False)
            body=(raw if path.endswith('json') else (HERE/'collection_review.html').read_text('utf-8-sig').replace('/*CATALOG*/[]',raw.replace('</','<\\/'))).encode()
            self.send_response(200);self.send_header('Content-Type',('application/json' if path.endswith('json') else 'text/html')+'; charset=UTF-8')
            self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers()
            if self.command=='GET':self.wfile.write(body)
            return
        m=re.fullmatch(r'/(DS\d\d)/(captioned\.mp4|clean\.mp4|ko\.srt|en\.srt|shots\.jpg)',path)
        if not m or m[1] not in EPISODES:return self.send_error(404)
        e,key=m.groups();_,w,o=route(e)
        f=w/'qa/shots.jpg' if key=='shots.jpg' else o/(e+'.'+key)
        if not (o/'checks.json').exists() or not f.is_file():return self.send_error(404)
        size=f.stat().st_size;a=0;b=size-1;partial=self.headers.get('Range','')
        if partial:
            g=re.fullmatch(r'bytes=(\d*)-(\d*)',partial)
            if not g or not any(g.groups()):return self.send_error(416)
            if g[1]:a=int(g[1]);b=min(int(g[2]),b) if g[2] else b
            else:a=max(0,size-int(g[2]))
            if not 0<=a<=b:return self.send_error(416)
        self.send_response(206 if partial else 200)
        self.send_header('Content-Type',{'.mp4':'video/mp4','.srt':'application/x-subrip','.jpg':'image/jpeg'}[f.suffix])
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Length',str(b-a+1))
        if partial:self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
        if f.suffix=='.srt':self.send_header('Content-Disposition','attachment; filename="'+f.name+'"')
        self.end_headers()
        if self.command=='HEAD':return
        try:
            with f.open('rb') as src:
                src.seek(a);left=b-a+1
                while left:
                    part=src.read(min(left,256*1024))
                    if not part:break
                    self.wfile.write(part);left-=len(part)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):pass
if __name__=='__main__':
    ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 9354),Review).serve_forever()
