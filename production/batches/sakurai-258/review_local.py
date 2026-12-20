"""Live review on 9357. Show only checked MP4s, and retain a separate previous-version link."""
from repair import OUTPUT,TEMP,BASE,TEACH,V3,OLD,folder,edits,regions
import collection_review as old
from inventory import load,HERE
from urllib.parse import urlsplit
from http.server import ThreadingHTTPServer
import json,html,re
PILOT=BASE.parent/'we01-pilot/review/intro-v2/WE01-intro.mp4'
LABELS={
'exchange':'달려들기부터 반격까지','jump':'점프의 위치·속도·가속도','horizontal':'같은 높이, 다른 착지점',
'backward':'이동과 발사 방향','mario_run':'착지 직후의 움직임','shake':'멈춤과 흔들림',
'impact':'피해량과 정지 배율','hunter':'같은 공격 다시 보기','final_fight':'파이널 파이트',
'wait_for_input':'로딩 중 전달한 정보','cutscene':'장비 발견과 조작 복귀','door_label':'문의 전환 시간',
'speed_dots':'픽셀과 프레임','Corridor':'복도의 바닥과 이동 속도','residual':'정지 후 남은 이동',
'rolling':'이동과 경계','held_input':'입력을 유지할 때','tangent':'경계의 방향','depth':'위아래가 겹친 지도',
'Corner':'표지와 실제 코너','hardware':'같은 시간의 남은 양','stick':'스틱의 방향과 크기','Dodge':'탄이 오고 피하는 순간',
'platform':'발판 확인','tutorial':'두 캐릭터의 도달 거리','branches':'결과 뒤의 선택','seed':'같은 시드로 재현',
'handicap':'능력과 경기 규칙','lobbies':'참가 전 알 수 있는 정보','spacing':'공격 거리 비교','regression':'재현과 확인 단계',
'changelog':'수정과 추가 구분','transitions':'페이드와 와이프','projectile':'포탄의 잔상','pivot':'중심과 회전축'}
PLAN=edits()
def ready(e):
    folder=OUTPUT/e
    if not (folder/'checks.json').is_file(): return False
    checks=load(folder/'checks.json')
    return checks['cuts']==regions(PLAN[int(e[2:])]) and all((folder/f).is_file() for f in checks['hashes'])
def route(e):
    if ready(e):return TEACH/e,TEMP/e,OUTPUT/e
    path=folder(e)
    return TEACH/e,path.parent.parent/e,path
def cards():
    data=load(V3/'chapters.json')
    for d in data:
        e=d['id'];n=int(e[2:])
        cuts=PLAN.get(n,[])
        current=ready(e)
        d['ready']=True
        d['stage']='보완본' if current else '기존 유지' if not cuts else '이전본'
        d['links']=[dict(at=a/60,label=LABELS.get(label,'보완 장면')) for a,b,label in regions(cuts)] if current else []
    return data
def reviewed_take(code,state):
    """Serve the four artifacts bound to the specific reviewed take only."""
    selected=state['delivered'].get(code)
    if not selected:return None
    take=(HERE/selected['folder']).resolve()
    if not take.is_relative_to(HERE/'local'):return None
    ep=selected['episode']
    if not re.fullmatch(r'[A-Z]{1,5}[0-9]{2}',ep):return None
    folder=take/'output'/ep
    receipt=folder/'receipt.json'
    audit=take/'qa'/'delivery-audit.json'
    if not receipt.is_file() or not audit.is_file():return None
    from inspect_design import sha
    check=load(audit)
    if not check.get('decodedBoth') or check['id']!=ep:return None
    if sha(receipt)!=check['receipt'] or check['receipt']!=selected['receipt']:return None
    outputs={part:folder/f'{ep}.{part}' for part in ('captioned.mp4','clean.mp4','ko.srt','en.srt')}
    if not all(f.is_file() and not f.is_symlink() for f in outputs.values()):return None
    return outputs

def queuepage():
    state=load(HERE/'state.json');items=load(HERE/'queue.json')
    out=[]
    for row in items:
        code=row['id'];draft=HERE/state['draftRoot'].get(row['category'],row['category'])/code
        title=row['topic'];engine='';status='대기'
        if (draft/'narration.json').exists():
            title=load(draft/'narration.json')['title'];status='대본 초안'
            if (draft/'edit-blueprint.json').exists():
                board=load(draft/'edit-blueprint.json')
                pick=board.get('nativeDecision',{})
                if isinstance(pick,dict):engine=pick.get('selected','')
                status='대본·콘티'
        status=state.get('prepared',{}).get(code,status)
        live=state.get('activeVoice',{})
        if live.get('code')==code:
            stage=HERE/live['folder']/'stage.json'
            if stage.is_file():
                current=load(stage)
                if current.get('code')==code:
                    n=len(list((stage.parent/'voice/chunks').glob('*-scene.wav')))
                    total=len(load(draft/'narration.json')['scenes'])
                    status={'synthesis':f'음성 생성 {n}/{total}',
                            'transcribing':'음성 인식 대조 중',
                            'review-asr-differences-and-listen':'발음 확인 대기'}.get(current['stage'],status)
                    assembly=stage.parent/'assembly.json'
                    if assembly.is_file():
                        step=load(assembly).get('stage')
                        status={'timing':'한영 자막 맞춤','encoding':'화면·음성 합성 중','auditing':'재생·자막 검사 중',
                                'inspect-voice':'발음 검토 중','inspect-job':'편집 점검 중',
                                'encoded-awaiting-review':'자체 검수 중'}.get(step,status)
        ready_take=reviewed_take(code,state)
        if code in state['delivered']:status='검수 대기' if ready_take else '검수 파일 확인 필요'
        status=html.escape(status)
        if ready_take:
            status+='<br>'+ ' · '.join(f'<a href="/work/{code}/{part}">{label}</a>' for part,label in
                     zip(ready_take,('영상 보기','무자막','한글','영문')))
        if code=='A01' and PILOT.is_file() and not ready_take:
            status+='<br><a href="/WE01-intro.mp4">도입 시안 · 16.6초</a>'
        out.append(f'<tr id="{code}"><td>{row["order"]}</td><td>{code}</td><td><a target="_blank" rel="noopener" href="{html.escape(row["source"],quote=True)}">{html.escape(title)}</a></td><td>{html.escape(str(engine))}</td><td>{status}</td></tr>')
    count=sum(ready('DS%02d'%n) for n in PLAN)
    return f"""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>얌얌코딩 · 다음 제작 순서</title>
<style>body{{margin:auto;max-width:1100px;background:#101813;color:#f0f7ed;font:16px/1.6 'Malgun Gothic',sans-serif;padding:4vw}}a{{color:#8be8d3}}header,td,th{{border-bottom:1px solid #325149;padding:12px;text-align:left}}td:not(:nth-child(3)){{white-space:nowrap}}th{{color:#ffdf86;position:sticky;top:0;background:#142c25}}table{{border-collapse:collapse;width:100%}}small{{color:#adc6bb}}@media(max-width:650px){{body{{font-size:14px}}td,th{{padding:6px}}td:first-child,th:first-child{{display:none}}}}</style>
<header><a href="/">디자인 세부 검수</a>　·　<a href="http://127.0.0.1:9355/">기존 258개 주제 작업표</a><h1>다음 제작 순서</h1>
<p>디자인 세부 18편 중 기존 유지 2편 · 보완본 검증 {count}/16편<br>기존 제작 근거 66개 주제 · 신규 검수본 {len(state['delivered'])}/192편</p>
<small>신규 192편　/　A 작업 태도부터 S 특별편까지. 제목을 누르면 공식 참고 영상이 열립니다. 엔진은 시연 계획에 따라 표시합니다. 진행 상황은 새로고침하면 갱신됩니다.</small></header>
<table><thead><tr><th>순서</th><th>번호</th><th>주제와 제목</th><th>시연</th><th>상태</th></tr></thead><tbody>{''.join(out)}</tbody></table></html>"""
def player():
    s=(TEACH/'collection_review.html').read_text('utf-8-sig')
    s=s.replace('ds18-review-t2','ds18-final-repair-4').replace('디자인 세부</div>','디자인 세부　·　<a href="/queue">다음 제작 순서</a></div>')
    s=s.replace('<div id="quality">','<div id="fixes" class="tools"></div><div id="quality">')
    s=s.replace('d.topic+(seen','d.topic+" · "+d.stage+(seen')
    s=s.replace("d.topic;\nv.src","d.topic+' · '+d.stage;\nv.src")
    start=s.index("$('quality').textContent=")
    end=s.index("$('chapters').replaceChildren()",start)
    s=s[:start]+"""$('fixes').replaceChildren();
    for(const a of d.links)add('fixes',time(a.at)+'　'+a.label,()=>{v.currentTime=Math.max(0,a.at-.2);v.play()},false);
    $('quality').textContent=(d.stage==='이전본'?'보완본 검증 전입니다. 지금은 이전 영상이 재생됩니다. 완료 후 새로고침해 주세요.':d.stage==='기존 유지'?'기존 검수본을 그대로 사용합니다.':'수정한 장면을 눌러 확인하세요.')+'　·　한영 자막 '+d.cues+'구간　';
    let orig=document.createElement('a');orig.href='http://127.0.0.1:9356/#'+d.id;orig.textContent='이전본 비교';orig.target='_blank';$('quality').appendChild(orig);
    """+s[end:]
    s=s.replace("seen.has(d.id)","seen.has(d.id+d.stage)").replace("seen.has(items[current]?.id)","seen.has(items[current]?.id+items[current]?.stage)").replace("let k=items[current].id;","let k=items[current].id+items[current].stage;").replace("seen.size","items.filter(d=>seen.has(d.id+d.stage)).length")
    return s.replace('/*CATALOG*/[]',json.dumps(cards(),ensure_ascii=False).replace('</','<\\/'))
class Review(old.Review):
    def send_media(self,file):
        size=file.stat().st_size
        start,end=0,size-1
        request=self.headers.get('Range')
        if request:
            match=re.fullmatch(r'bytes=([0-9]*)-([0-9]*)',request)
            if not match or not any(match.groups()):return self.send_error(416)
            if match[1]:
                start=int(match[1])
                if match[2]:end=min(end,int(match[2]))
            else:start=max(0,size-int(match[2]))
            if not 0<=start<=end:return self.send_error(416)
        self.send_response(206 if request else 200)
        self.send_header('Content-Type','video/mp4' if file.suffix=='.mp4' else 'application/x-subrip')
        if file.suffix=='.srt':
            self.send_header('Content-Disposition','attachment; filename="'+file.name+'"')
        self.send_header('Cache-Control','no-store')
        self.send_header('Accept-Ranges','bytes')
        if request:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length',str(end-start+1))
        self.end_headers()
        if self.command=='GET':
            try:
                with file.open('rb') as stream:
                    stream.seek(start)
                    remaining=end-start+1
                    while remaining:
                        piece=stream.read(min(remaining,1024*512))
                        if not piece:break
                        self.wfile.write(piece)
                        remaining-=len(piece)
            except (ConnectionResetError,ConnectionAbortedError,BrokenPipeError):pass
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/WE01-intro.mp4' and PILOT.is_file():
            return self.send_media(PILOT)
        item=re.fullmatch(r'/work/([A-Z][0-9]{2})/(captioned\.mp4|clean\.mp4|ko\.srt|en\.srt)',path)
        if item:
            files=reviewed_take(item[1],load(HERE/'state.json'))
            if not files:return self.send_error(404)
            return self.send_media(files[item[2]])
        if path not in ('/','/index.html','/index.json','/queue'):return super().do_GET()
        body=(queuepage() if path=='/queue' else json.dumps(cards(),ensure_ascii=False) if path=='/index.json' else player()).encode()
        self.send_response(200)
        self.send_header('Content-Type',('application/json' if path.endswith('json') else 'text/html')+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)));self.end_headers()
        if self.command=='GET':self.wfile.write(body)
if __name__=='__main__':
    old.route=route
    ThreadingHTTPServer(('127.0.0.1',9357),Review).serve_forever()
