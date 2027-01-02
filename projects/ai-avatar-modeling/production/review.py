"""Build one portable offline review and serve allowlisted delivery files on loopback."""
from record import src,work
import base64,io,json,re,sys,os
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
part=src.parent.name
output=work/'delivery/output'/part
segments=[('hook','깜박일 때 남는 선'),('input','전신 그림과 Tripo'),('kit','Charakuru로 표정 붙이기'),
          ('clay','01  얼굴 밑모델 고르기'),('overlay','02  기준 그림 포개기'),('parts','03  눈의 구조 분해하기'),
          ('blink','04  움직이는 눈꺼풀'),('measure','05  홍채 위치 재기'),('lens','06  가까이에서 본 얼굴'),
          ('edit','07  AI에게 수정 요청하기'),('hair','08  앞머리의 두께'),('light','09  조명과 법선'),
          ('final','같은 순간 다시 보기')]
def images():
    for a,b,n in [('seam','blink',40),('apart','mesh',40),('oph','persp',24),('full','flat',35),('dark','lit',24)]:
        for i in range(n+1):
            yield f'{a}{i}'
            yield f'{b}{i}'
    yield 'portrait'
    for i in range(0,25,3):yield f'wide{i}'
def data(im,quality=89):
    buf=io.BytesIO()
    im.save(buf,'WEBP',quality=quality,method=3)
    return 'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')
def figures():
    p=work/'tiles.json'
    names=list(images())
    if p.exists() and all((work/'actors'/f'{name}.png').stat().st_mtime<p.stat().st_mtime for name in names):
        return json.loads(p.read_text())
    out={}
    for name in names:
        with Image.open(work/'actors'/f'{name}.png') as im:
            im.thumbnail((632,632),Image.Resampling.LANCZOS)
            out[name]=data(im)
    p.write_text(json.dumps(out,separators=(',',':')),encoding='ascii')
    return out

def chapters(rows):
    return [dict(name=title,at=round(next(r['first'] for r in rows if r['key']==key)/60,4)) for key,title in segments]
def page(sample=False):
    from plates import film
    if sample:
        from finish import timing
        rows=timing()
        duration=0
    else:
        seq=json.loads((work/'edit/timing.json').read_text(encoding='utf8'))
        rows=seq['rows'];duration=round(seq['frames']/60)
    slots={'TIME':f'{duration//60}분 {duration%60:02d}초' if not sample else '장면 확인',
           'POSTER':data(film('hook',.187),96),
           'CHAPTERS':json.dumps(chapters(rows),ensure_ascii=False),
           'REQUESTS':(src/'requests.json').read_text(encoding='utf8'),
           'SPRITES':json.dumps(figures(),separators=(',',':'))}
    s=(src/'practice.html').read_text(encoding='utf8')
    for k,v in slots.items():s=s.replace('@@'+k+'@@',v)
    assert '@@' not in s
    if not sample:
        for f in deliverables:
            if f!='practice.html':
                assert (output/f).exists(),f
    dst=work/'inspect.html' if sample else output/'practice.html'
    dst.write_text(s,encoding='utf8')
    print(dst,dst.stat().st_size,flush=True)
    if not sample:
        (work/'chapters.json').write_text(slots['CHAPTERS'],encoding='utf8')
deliverables={'practice.html':'text/html; charset=utf-8',**{part+'.'+k:'video/mp4' if k.endswith('mp4') else 'text/plain; charset=utf-8' for k in ('captioned.mp4','clean.mp4','ko.srt','en.srt')}}
class Review(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_HEAD(self):self.do_GET()
    def do_GET(self):
        k=urlsplit(self.path).path[1:]
        if not k or k=='index.html':k='practice.html'
        if k=='favicon.ico':self.send_response(204);self.end_headers();return
        if k not in deliverables:return self.send_error(404)
        f=output/k
        if not f.is_file():return self.send_error(404)
        size=f.stat().st_size
        head=self.headers.get('Range')
        bounds=re.fullmatch(r'bytes=(\d*)-(\d*)',head or '')
        start,end=0,size-1
        if head:
            if not bounds or not any(bounds.groups()):return self.send_error(416)
            a,b=bounds.groups()
            if a:start=int(a);end=min(end,int(b or end))
            else:start=max(0,size-int(b))
            if end<start:return self.send_error(416)
        self.send_response(206 if head else 200)
        if head:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.send_header('Content-Type',deliverables[k])
        self.send_header('Content-Length',str(end-start+1))
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        if self.command=='HEAD':return
        try:
            with f.open('rb') as fp:
                fp.seek(start);count=end-start+1
                while count:
                    b=fp.read(min(count,1024*256))
                    if not b:break
                    self.wfile.write(b);count-=len(b)
        except (BrokenPipeError,ConnectionError):return
if __name__=='__main__':
    if 'serve' in sys.argv:
        with ThreadingHTTPServer(('127.0.0.1',9388),Review) as server:
            print('http://127.0.0.1:9388/',flush=True)
            server.serve_forever()
    else:page('sample' in sys.argv)
