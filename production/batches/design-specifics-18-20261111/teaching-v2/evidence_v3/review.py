"""Review manifest, independent waveform alignment and the local-only v3 player."""
from render import *
from scipy.signal import correlate
from http.server import ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor
import collection_review as old
from urllib.request import Request,urlopen
URL='http://127.0.0.1:9356/'
keep={5,15,16,17,18}
def current(n):
    return (OUT if n in RANGES else OLD/'output')/f'DS{n:02}'
def route(e):
    n=int(e[2:])
    return BASE/e,(directory(n) if n in RANGES else OLD/e),current(n)
def align(path,n,w,cues):
    speech=load(w/'speech.json')
    def decode(src):
        b=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(src),'-vn','-ac','1','-ar','12000','-f','f32le','-'],creationflags=subprocess.CREATE_NO_WINDOW)
        return np.frombuffer(b,dtype='float32')
    ref=decode(speech['stem']);aac=decode(path)
    matches=[];loud=[]
    for it in cues:
        start,end=[round(12000*s) for s in timestamps(it)]
        x=ref[start-24000:end-24000];y=aac[start-1440:end+1440]
        cc=correlate(y,x,mode='valid',method='fft')
        best=int(np.argmax(cc))
        b=y[best:best+len(x)]
        value=float(cc[best]/np.sqrt(np.sum(x*x)*np.sum(b*b)))
        matches.append((int(it[0]),round(value,4),round(abs(best-1440)/12,2)))
        loud.append(round(float(20*np.log10(rms(b)+1e-9)),2))
    save(w/'sync.json',dict(data=matches,levels=loud))
    assert max(m[2]for m in matches)<=40 and min(m[1]for m in matches)>.63 and min(loud)>-50,sorted(matches,key=lambda m:m[1])[:3]
    return dict(cues=len(matches),maxOffsetMs=max(m[2]for m in matches),minimumMatch=min(m[1]for m in matches),minimumRmsDbfs=min(loud))
def images(n,path,w,z):
    a,b=RANGES[n];total=z['clockFrames']
    ep=w.name
    data=load(work(n)/('render-plan.json' if n<=2 else 'edit.json'))['segments']
    grid=Image.open(OLD/ep/'qa/shots.jpg').convert('RGB')
    clk=0;subs={};j=0;game=0
    for row in data:
        length=row['frames'];mid=clk+int(.54*length)
        if row['kind']=='game':game+=length-max(0,min(clk+length,b)-max(clk,a))
        if row['kind'] not in ('brand','member'):
            if a<=mid<b:subs[mid]=j
            j+=1
        clk+=length
    assert clk==total
    if live_window(n) and n!=8:game+=round(live_window(n)[2]*60)
    times=sorted(set([a-5,a+6,b-6,b+5,*subs,*range(a+99,b-36,240)]))
    first=times[0]-3
    needed='+'.join(f'eq(n\\,{k-first})'for k in times)
    v=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','3','-ss',str(first/60),'-i',str(path),'-an','-t',str((times[-1]-first+5)/60),'-filter_threads','2','-vf',f'select={needed},scale=400:224','-fps_mode','passthrough','-frames:v',str(len(times)),'-pix_fmt','rgb24','-f','rawvideo','-'],creationflags=subprocess.CREATE_NO_WINDOW)
    sz=400*224*3
    assert len(v)==sz*len(times),(len(v),sz*len(times))
    sheet=Image.new('RGB',(1200,250*((len(times)+2)//3)),BG);dd=ImageDraw.Draw(sheet)
    for i,k in enumerate(times):
        frame=Image.frombytes('RGB',(400,224),v[i*sz:(i+1)*sz])
        xx=i%3*400;yy=i//3*250;sheet.paste(frame,(xx,yy+23))
        dd.text((xx+12,yy+1),f'{ep}  {k/60:06.2f} s',fill=WH,font=font(16))
        if a<=k<b:assert np.array(frame)[:180].std()>12,(n,k)
        if k in subs:
            idx=subs[k];x=idx%4*320;y=idx//4*200
            ImageDraw.Draw(grid).rectangle((x,y,x+319,y+199),fill=BG)
            ImageDraw.Draw(grid).text((x+7,y+1),f'{ep}    v3   {k//3600:02}:{k//60%60:02}',fill=G,font=font(14))
            grid.paste(frame.resize((320,180)),(x,y+19))
    folder=w/'qa';folder.mkdir(exist_ok=True)
    sheet.save(folder/'details.jpg',quality=93)
    full=Image.new('RGB',(1280,grid.height+sheet.height+20),BG);full.paste(grid,(0,0));full.paste(sheet,(40,grid.height+20))
    full.save(folder/'shots.jpg',quality=92)
    return game,len(times)
def qa(n):
    w=directory(n);e=w.name
    o=OUT/e
    z=load(source(n).parent/'checks.json')
    cut=load(w/'splice.json');a,b=RANGES[n];assert all(l<=a<b<=h for l,h in cut.values())
    m=o/f'{e}.captioned.mp4'
    prior=source(n).parent
    for tag,(l,h) in cut.items():
        p=o/f'{e}.{tag}.mp4'
        info=params(p);assert int(info['nb_frames'])==z['clockFrames'] and info['avg_frame_rate']=='60/1' and (info['width'],info['height'])==(1920,1080)
        # Verify decode at the start, through the entire rendered replacement and past the next independently decodable picture.
        ff('-threads',3,'-ss',max(0,l/60-0.4),'-i',p,'-an','-t',(h-l)/60+.9,'-f','null','-')
    ko=cues(o/f'{e}.ko.srt')
    assert len(ko)==z['manualCues'] and list(map(timestamps,ko))==list(map(timestamps,cues(o/f'{e}.en.srt')))
    sync=align(m,n,w,ko)
    game,count=images(n,m,w,z)
    checks=dict(episode=e,duration=z['duration'],clockFrames=z['clockFrames'],manualCues=len(ko),gamePercentage=100*game/z['bodyFrames'],gameFrames=game,bodyFrames=z['bodyFrames'],sourceReceipt=z['receipt'],replacement=[a,b],decode='both changed intervals and adjoining boundaries',reviewSamples=count,audio=sync,hashes={file.name:sha(file) for file in o.glob(e+'.*')},humanReviewed=False,youtubeAuthorized=False)
    save(o/'checks.json',checks)
    print('verified',e,sync,flush=True)
def wait(n):
    w=directory(n)
    for _ in range(540):
        if (w/'mix-ok.txt').exists():
            if (OUT/w.name/'checks.json').exists() and (OUT/w.name/'checks.json').stat().st_mtime>=(w/'mix-ok.txt').stat().st_mtime:return
            qa(n);return
        time.sleep(2)
    raise TimeoutError(n)
if __name__=='__main__' and sys.argv[1]=='check':
    run(wait,[int(x) for x in sys.argv[2:]] or [3,7,9,12,1,2,4,6,8,10,11,13,14])


COMMENTS={
1:'타격 직전과 직후, 마지막 결과를 같은 지형 위에서 비교합니다.',
2:'마리오와 쿠파의 위치를 짚고, 같은 입력에서 출발과 정지 지점을 비교합니다.',
3:'이륙 초반의 속도와 가속도가 달라지는 순간을 시간별 높이로 비교합니다.',
4:'Unity에서 접촉 직후와 정지 해제 직전을 확대해 두 끝점을 표시합니다.',
6:'문을 통과하는 실제 영상 옆에 조작과 전환의 진행 막대를 배치했습니다.',
7:'256픽셀 이동에 걸리는 시간을 초당 60프레임 기준으로 계산합니다.',
8:'동일한 끝선에서 정지와 낙하를 비교하고 Unity에서 경계 접촉 시점을 확인합니다.',
9:'노란 방향 표지와 같은 순간의 미니맵을 확대한 뒤 실제 코너를 다시 봅니다.',
10:'메테오스 최적화 사례에 맞춰 같은 퍼즐의 판단 시간이 줄어드는 원리를 보여 줍니다.',
11:'스틱이 기울기 기준을 넘은 시각을 비교하고 버튼 대시와 구분합니다.',
12:'표적에 닿을 수 있는지와 실패 후 다시 시도할 수 있는지를 두 캐릭터로 설명합니다.',
13:'용사의 실제 커맨드 두 목록과 선택 행을 나란히 보여 줍니다.',
14:'추격 기회가 생기는 원리와 참가자가 바꾸는 설정 항목을 구분합니다.'}
def index():
    data=[]
    for card in old.index():
        ep=card['id'];n=int(ep[2:]);w=current(n)
        q=load(w/'checks.json')
        assert q['duration']==card['duration']
        card.update(actual=q['gamePercentage'],ready=True,revision=COMMENTS.get(n,'기존 검수본 유지'),jump=round(RANGES[n][0]/60,3) if n in RANGES else None)
        data.append(card)
    return data
def html():
    s=(BASE/'collection_review.html').read_text('utf8')
    s=s.replace('ds18-review-t2','ds18-evidence-v3').replace('디자인 세부</div>','디자인 세부　/　13편 수정 · 5편 유지</div>')
    s=s.replace('<div id="quality">','<div class="tools" style="margin-top:12px"><span id="changes" style="color:#bceada"></span><button id="jump" style="color:#ffdf86">수정 장면 보기</button></div><div id="quality">')
    s=s.replace("d.topic+(seen", "d.topic+(d.jump==null?' · 유지':' · 수정')+(seen")
    s=s.replace("$('quality').textContent=", """$('changes').textContent=d.revision;
$('jump').hidden=d.jump==null;
$('jump').textContent='▶ 수정 장면 '+time(d.jump||0);
$('jump').onclick=()=>{v.currentTime=Math.max(0,d.jump-.5);v.play().catch(()=>{})};
$('quality').textContent=""")
    return s.replace('/*CATALOG*/[]',json.dumps(index(),ensure_ascii=False).replace('</','<\\/'))
class Player(old.Review):
    def do_GET(self):
        from urllib.parse import urlsplit
        url=urlsplit(self.path).path
        if url not in ('/','/index.html','/index.json'):return super().do_GET()
        data=(json.dumps(index(),ensure_ascii=False) if url=='/index.json' else html()).encode()
        self.send_response(200);self.send_header('Content-Type',('application/json' if url.endswith('json') else 'text/html')+'; charset=UTF-8')
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)));self.end_headers()
        if self.command=='GET':self.wfile.write(data)
def serve():
    # Keep the original 9354 player and its review marks intact.
    save(WORK/'chapters.json',old.index())
    old.route=route
    old.index=lambda:load(WORK/'chapters.json')
    ThreadingHTTPServer(('127.0.0.1',9356),Player).serve_forever()
def fetch(ep,kind,m):
    f=URL+ep+'/'+kind
    for query,b in (('0-511',True),('-512',False)):
        with urlopen(Request(f,headers={'Range':'bytes='+query}),timeout=10)as resp,m.open('rb')as file:
            if not b:file.seek(-512,2)
            assert resp.status==206 and resp.read()==file.read(512)
def audit():
    board=json.load(urlopen(URL+'index.json'))
    assert len(board)==18 and board==index() and len(set(i['id']for i in board))==18
    assert len(RANGES)==13 and keep==set(range(1,19))-set(RANGES)
    script=urlopen(URL).read().decode('utf8').split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check'],input=script.encode(),check=True)
    rows=[]
    for n,v in enumerate(board,1):
        ep=v['id'];o=current(n);q=load(o/'checks.json')
        assert ep==f'DS{n:02}' and v['ready']
        if n in keep:
            orig=next(z for z in load(BASE/'collection-review-20261212.json')['episodes'] if z['episode']==ep)
            hashes=orig['hashes']
        else:
            hashes=q['hashes']
            assert q['replacement']==list(RANGES[n]) and q['audio']['cues']==v['cues']
            assert (directory(n)/'mix-ok.txt').read_text()==sha(directory(n)/'mix.m4a')
        for kind in ['clean.mp4','captioned.mp4','ko.srt','en.srt']:
            f=o/(ep+'.'+kind)
            fetch(ep,kind,f)
            if n in keep:assert sha(f)==hashes[f.name]
        fetch(ep,'shots.jpg',route(ep)[1]/'qa/shots.jpg')
        rows.append(dict(episode=ep,duration=v['duration'],review=URL+'#'+ep,change=v['revision'],interval=q.get('replacement'),screenShare=round(v['actual'],2),cues=v['cues'],sync=q.get('audio'),samples=q.get('reviewSamples'),hashes=hashes))
        print('checked',ep,flush=True)
    save(Path(__file__).with_name('review-20261212.json'),dict(asOf='2026-12-12',reviewOnly=True,userApproved=False,uploaded=False,reviewUrl=URL,episodes=rows))
if __name__=='__main__' and sys.argv[1]=='serve':serve()
if __name__=='__main__' and sys.argv[1]=='audit':audit()
