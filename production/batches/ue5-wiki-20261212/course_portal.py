"""Loopback only. Serve visible review assets with MP4 byte ranges. No directory listing."""
from course_scope import *
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,unquote
from course_titles import catalog,titled
import threading, mimetypes, traceback
def load(path,default=None):
    try:return read(path)
    except (FileNotFoundError,PermissionError,ValueError):return default or {}
def snapshot():
    current=load(BASE/'status.json')
    if current.get('edition')=='20261229':
        return current
    book=catalog()
    rows=[]
    for k,section in book['sections'].items():
        info=titled(k,lesson(k),book);n=len(info['scenes'])
        files=dest(k);v=load(files/'verification.json')
        correcting=(k=='2.3' and (WORK/'continuous/2.3/new-voice/checked.json').is_file()
                    and v.get('correctedVoice')!=[20,34])
        ok=bool(v and (files/'decoded-qa.json').exists() and (k=='6.1' or (files/'review-ready.json').is_file())
                and not correcting and all((files/(k+'.'+ext)).is_file() for ext in ('ko.srt','en.srt','clean.mp4','captioned.mp4')))
        count=n if ok else done_takes(k)
        voice=load(WORK/(k+'-voice.json'));cut=load(WORK/(k+'-edit.json'));asr=load(WORK/(k+'-asr.json'))
        timeline=load(files/'timeline.json') if ok else []
        if ok:assert len(timeline)==n
        row=dict(k=k,n=n,count=count,**section,outcome=info['outcome'],
                 edit=v['files'][k+'.captioned.mp4']['sha256'][:16] if ok else None,
                 ready=ok,list=[[r['start']/60,info['scenes'][i]['label']] for i,r in enumerate(timeline)])
        sec=round(v.get('frames',0)/60)
        row['time']=f'{sec//60}:{sec%60:02d}'
        if ok:status='검수 대기';detail=row['time']+' · 한영 자막 · 1080p60'
        elif cut.get('state')=='failed' or voice.get('state')=='failed' or asr.get('state')=='failed':
            status='확인 필요';detail='제작 기록을 확인하세요';row['problem']=True
        elif correcting:
            status='보완본 검사 중';detail='의자 방향 안내와 20·34번 발음 대조'
        elif count<n or not ready_audio(k):
            status=voice.get('message','내레이션 순서 대기');detail=f'음성 {count} / {n}'
        elif (files/'decoded-qa.json').exists():status=asr.get('message','음성 대조 대기');detail='영상 검사 통과 · 발음 확인 중'
        else:status=cut.get('message','장면 편집 대기');detail=f'음성 {count} / {n}'
        row.update(status=status,detail=detail);rows.append(row)
    shots=load(REVIEW/'capture-progress.json').get('takes',{})
    return dict(updated=now(),bookTitle=book['bookTitle'],wikiTitle=book['wikiTitle'],source=book['source'],
                rows=rows,voice=sum(r['count'] for r in rows),takes=list(shots.values()).count('verified'))
def publish():
    data=snapshot()
    if data.get('edition')=='20261229':return data
    raw=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
    save(BASE/'course.html',(HERE/'course_page.html').read_text(encoding='utf8').replace('@@DATA@@',raw))
    save(BASE/'status.json',raw)
    return data
def refresh():
    while True:
        time.sleep(16)
        try:
            if all(r['ready'] for r in publish()['rows']):break
        except Exception:traceback.print_exc()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):self.serve(False)
    def do_HEAD(self):self.serve(True)
    def serve(self,head):
        url=urlsplit(self.path)
        path=unquote(url.path).removeprefix('/') or 'course.html'
        if self.headers.get('Host','').split(':')[0] not in ('localhost','127.0.0.1'):return self.send_error(403)
        master=re.fullmatch(r'delivery/(\d\.\d)/\1\.(?:captioned\.mp4|clean\.mp4|ko\.srt|en\.srt)',path)
        if not (master and master[1] in ALL) and not re.fullmatch(r'(?:index\.html|note-audit\.html|course\.html|status\.json|captures/[\d.-]+\.(?:png|jpg|mp4)|work/ue-native-v1/clips/[\d.-]+\.mp4|review/(?:[\w.-]+/)?[\w.-]+\.(?:jpg|png|mp4|srt|html))',path):return self.send_error(404)
        f=(BASE/path).resolve()
        if not f.is_relative_to(BASE.resolve()) or not f.is_file():return self.send_error(404)
        size=f.stat().st_size;start=0;stop=size-1
        m=re.fullmatch(r'bytes=(\d*)-(\d*)',self.headers.get('Range',''))
        if m:
            if m[1]:
                start=int(m[1]);stop=min(stop,int(m[2] or stop))
            elif m[2]:start=max(0,size-int(m[2]))
            if start>stop:return self.send_error(416)
        mime={'.html':'text/html; charset=utf-8','.json':'application/json; charset=utf-8','.srt':'application/x-subrip','.mp4':'video/mp4'}.get(f.suffix,mimetypes.guess_type(str(f))[0])
        self.send_response(206 if m else 200)
        self.send_header('Content-Type',mime);self.send_header('Accept-Ranges','bytes')
        self.send_header('Cache-Control','no-store' if f.suffix in ('.html','.json') else 'private,max-age=300')
        self.send_header('Content-Length',str(stop-start+1))
        if m:self.send_header('Content-Range',f'bytes {start}-{stop}/{size}')
        self.end_headers()
        if head:return
        try:
            with f.open('rb') as content:
                content.seek(start)
                while start<=stop:
                    block=content.read(min(1024*128,stop-start+1))
                    if not block:break
                    self.wfile.write(block);start+=len(block)
        except (ConnectionResetError,ConnectionAbortedError,BrokenPipeError):pass
if __name__=='__main__':
    rootcheck()
    if '--run' in sys.argv:
        with hold('server'):
            server=ThreadingHTTPServer(('127.0.0.1',9395),Handler)
            publish();threading.Thread(target=refresh,daemon=True).start()
            print('http://127.0.0.1:9395/',flush=True)
            server.serve_forever()
    else:print([(r['k'],r['status']) for r in publish()['rows']])
