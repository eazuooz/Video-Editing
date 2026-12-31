"""Make the one-click, local-only review set from verified deliverables."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json,re,sys
from urllib.parse import urlsplit
import verify49 as qa

from review_local import Review

DIR=Path(__file__).resolve().parent
ROOT=qa.ROOT
CATALOG=DIR/'review.json'
HISTORY=qa.SOURCE.parent
PORT=9374
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))

def records():
    report=read(qa.SOURCE)
    result=[]
    for r in sorted(report['rows'],key=lambda x:(x['rank'],x['id'])):
        if r['rank']>=4:continue
        code=r['id']
        paths=qa.inputs(code)
        visit=read(qa.QA/(code+'.json'))
        assert qa.signature(paths)==visit['inputs'],code
        # There are three deliberate pauses in the concert episode. Compare with the previous cut.
        flags=visit['flags'][:]
        if code=='M16' and 'body-silence' in flags:
            original=read(HISTORY/'analysis/M16.json')['audio']['silent']
            current=visit['bodySilences']
            assert len(original)==len(current)==3
            assert all(abs(a-b)<.055 for x,y in zip(original,current)for a,b in zip(x,y))
            flags.remove('body-silence')
        assert not flags,(code,flags)
        changes=sorted(read(paths['notes']),key=lambda c:c['at'])
        title=paths['video'].parent/'title.txt'
        name=title.read_text(encoding='utf-8-sig').strip() if title.exists() else r['title']
        issues=[dict(at=x['sec'],type=x['kind'],reason=x['reason']) for x in r['issues']]
        result.append(dict(code=code,title=name,topic=r['topic'],rank=r['rank'],group=report['categories'][code[0]],
                           duration=visit['duration'],before=r['metrics']['duration'],changes=changes,issues=issues,
                           digest=visit['sha256'],lufs=visit['lufs'],ko=visit['ko'],en=visit['en'],source=r['where']))
    assert [sum(x['rank']==i for x in result)for i in (1,2,3)]==[10,18,21]
    CATALOG.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    print('review',len(result),round(sum(x['duration'] for x in result),2))

def originals():
    mapping={'C19pub':'C19','C19':'C19local','C10b':'C10'}
    return {mapping.get(r['code'],r['code']):r for name in ('core','archive1','archive2')for r in read(HISTORY/(name+'.json'))}

def vtt(file,lang):
    raw=file.read_text(encoding='utf-8-sig').replace('\r','').strip()
    def time(m):
        return m[0].replace(',','.')+(' line:7%' if lang=='en' else '')
    return ('WEBVTT\n\n'+re.sub(r'\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}',time,raw)+'\n').encode()

class Player(BaseHTTPRequestHandler):
    send_media=Review.send_media
    def body(self,data,kind):
        self.send_response(200)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        if self.command=='GET':self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host') not in (f'127.0.0.1:{PORT}',f'localhost:{PORT}'):
            return self.send_error(403)
        path=urlsplit(self.path).path
        if path=='/health':return self.body(b'yamyam-revision49','text/plain')
        if path in ('/','/index.html'):return self.body((DIR/'index.html').read_bytes(),'text/html')
        if path=='/review.json':return self.body(CATALOG.read_bytes(),'application/json')
        route=re.fullmatch(r'/(old|new)/([A-S]\d{2})/(video\.mp4|(ko|en)\.(srt|vtt))',path)
        if not route or route[2] not in self.server.codes:return self.send_error(404)
        rev,code,name,lang,extension=route.groups()
        if rev=='old':
            row=self.server.archive[code]
            file=Path(row[lang or 'file'])
        else:file=qa.inputs(code)[lang or 'video']
        if not file.is_file():return self.send_error(404)
        if extension=='vtt':return self.body(vtt(file,lang),'text/vtt')
        return self.send_media(file)
    do_HEAD=do_GET

if __name__=='__main__':
    if '--build' in sys.argv:records()
    else:
        server=ThreadingHTTPServer(('127.0.0.1',PORT),Player)
        server.codes={r['code'] for r in read(CATALOG)}
        server.archive=originals()
        server.serve_forever()
