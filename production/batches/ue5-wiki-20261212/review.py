"""Build local, offline lecture review from the wiki capture indices and bilingual shot scripts."""
from pathlib import Path
import json, re, hashlib, html, sys, subprocess
from voice import BASE, HERE, plan
from PIL import Image
from course_titles import catalog
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
batch=read(HERE/'batch.json')
book=catalog()
notes={n['key']:n for n in batch['notes']}
checks={
'6.1':'2초가 지나면 문구가 사라진다. 계속 움직이는 구는 6.2 동작을 더한 비교 시연이다. 실제 첫 실습의 구는 고정된다.',
'6.2':'로컬 X축을 돌린 뒤 카메라만 이동한다. 기존 시연은 Z축 회전이므로 재촬영 대상이다. 바닥 타일과 구의 중심을 동시에 확인한다.',
'6.3':'카메라 이동 전후 글자와 화면 모서리 사이의 간격을 본다. 위젯을 한 번 만들어 보관한다.',
'6.4':'트리거 네 곳 중 세 곳에 들어가며 카운트가 0에서 3까지 올라간다. 박스 안에 머무는 동안 숫자가 계속 오르는지 확인한다. 시작값을 쉽게 읽도록 그래프의 첫 문구 대신 0을 표시했다.',
'7.1':'템플릿의 초록 원판에서 먼저 점프해 본다. 새 맵에서 시작 위치와 기본 폰 클래스를 각각 바꾼다.',
'7.2':'수직으로 떨어지는 구가 플레이어 쪽으로 방향을 바꾸는 시점을 찾는다. 두 위치의 차를 뒤집었을 때와 비교한다.',
'7.3':'구와 부딪히는 경우와 원뿔을 통과하는 경우를 구분한다. 숨김, 충돌 해제, 빠져나오면서 다시 표시하는 처리를 분리한다.',
'7.4':'실패와 성공을 각각 확인한다. 네 번째 아이템을 먼저 기록하고 판정한다. 실제 시연은 구 세 개이며 그래프의 네 개 예시와 구분한다.',
'5.4':'5.3에서 예고한 다음 강의다. 시퀀스 자동 재생을 끄고, 미리보기에서 Flag와 Idle → Walk → Idle 전환을 함께 본다.',
'2.3':'기존 Bridge 화면과 현재 Fab 경로를 구분한다. 마지막 그림은 에디터다. 패키지 폴더에서 실제로 실행되는 모습은 추가 촬영해야 한다.',
'3.4':'벽의 옆선과 표면 줄눈을 따로 본다. 높이로 바꾼 UV를 세 텍스처에 공유하는 과정을 보충한다.',
'4.2':'두 분수의 생성 시각과 입자의 수명을 분리한다. 스크래치 패드에서 값 읽기 → 계산 → 저장을 보여 주고 Spawn과 Update를 대조한다.',
'4.3':'같은 언덕을 위와 지상에서 본다. 땅의 높이를 바꾸는 조각과 바닥의 색을 바꾸는 페인트를 구별한다.',
'5.2':'한 대를 이동시키는 기존 영상에 두 카메라 전환을 보충한다. 39→40, 59→60 프레임의 위·아래 시점을 비교한다.'}
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def fmt(sec):return '%d:%02d'%(sec//60,sec%60)
def attr(s):return html.escape(s,quote=True)
ep=[]; assets={};errors=[]
vid={r['name']:r for r in read(BASE/'review/demos.json')}
master=BASE/'review/6.1-assembly'
times=[]
if (master/'verification.json').is_file():
    proof=read(master/'verification.json')
    times=read(master/'timeline.json')
    assert proof['allTimestamps'] and (proof.get('isNative') or
        (proof.get('followAlong') and all(proof['scenes'][i]['type']=='UE5.8 C++' for i in (0,23))))
    assert digest(master/'6.1.captioned.mp4')==proof['files']['6.1.captioned.mp4']['sha256']
    assert [t['scene'] for t in times]==list(range(1,31))
    assert [t['start'] for t in times]==[sum(v['frames'] for v in times[:i]) for i in range(30)]
    assert sum(v['frames'] for v in times)==proof['frames']
for key in [*book['sections'],*batch['policy']['comparisonOnly']]:
    src='5.1' if key=='5.2' else key
    r=read(HERE/'episodes'/(key+'.json'))
    if key in book['sections']:
        from walk_cut import current
        r=current(key)
    assert r['key']==key
    text=(BASE/'work'/(src+'.txt')).read_text(encoding='utf8')
    refs={int(i):(t,n) for i,t,n in re.findall(r'\[(\d+) (image|video) ([^\]\n]+)\]',text)}
    assert r['scenes'] and sum('안녕하세요' in s['ko'] for s in r['scenes'])==1,key
    r.update(wiki=notes[src]['wiki'],check=checks[key],group=r.get('chapter','보충 실습'))
    for j,s in enumerate(r['scenes']):
        assert all(s[x] for x in ['ko','en','label','asset'])
        t,n=refs[s['asset']]
        f=BASE/'captures'/('%s-%02d.%s'%(src,s['asset'],'mp4' if t=='video' else 'png'))
        assert f.exists(),(key,j+1,f)
        assert f.stat().st_size>100
        if f.name not in assets:
            if t=='video':
                dims=vid[f.name]
            else:
                with Image.open(f) as im:
                    dims=dict(w=im.width,h=im.height)
                    im.verify()
            assets[f.name]=dict(wiki=notes[src]['wiki'],index=s['asset'],source=n,sha256=digest(f),**dims)
        s['path']='captures/'+f.name
        s['type']=t
        if key=='6.2' and f.name=='6.2-47.mp4':
            lab=Path('work/ue-native-v1/clips/6.2-47.mp4')
            if (BASE/lab.with_suffix('.json')).is_file():
                capture=read(BASE/lab.with_suffix('.json'))
                assert capture['clip']=='c62' and capture['sha256']==digest(BASE/lab)
                assert capture['encoded']['fullPtsVerified'] and capture['sourceFrames']==420
                assert capture['nativeSize']==[1920,1080] and capture['requestedFPS']==60
                s['lab']=lab.as_posix()
                r['check']='UE 5.8 C++ 비교 시연입니다. 위키 시연의 Z축 회전을 실습과 같은 로컬 X축으로 고쳤습니다. 누르고 있는 동안 매 틱 10°씩 두 바퀴 돕니다. 이후 공의 중심은 월드 좌표에 고정되고 카메라만 움직입니다.'
        if key=='6.1' and times:
            assert len(times)==len(r['scenes'])
            s['start']=times[j]['start']/60
        if key=='6.1' and t=='image':
            layout=f'review/6.1-frames/{j+1}.jpg'
            if (BASE/layout).is_file():s['layout']=layout
        if j and r['scenes'][j-1]['ko']==s['ko']: errors.append((key,j))
    ep.append(r)
assert not errors,errors
links=[]
supplement={'3.4':'3.4','4.2':'4.2','4.3':'4.3','5.1':'5.2'}
for n in batch['notes']:
    k=n['key']; t=n['topic'].replace('~','–'); num,t=t.split(' ',1)
    if n['youtube']:
        y,d,date,name,at,why=n['youtube']
        m,s=map(int,at.split(':'))
        url='https://www.youtube.com/watch?v='+y+'&t='+str(m*60+s)+'s'
        go='<a href="'+url+'" target="_blank" rel="noopener">'+attr(name)+' ↗</a><small>'+at+' 확인 · 전체 '+fmt(d)+' · '+date+'</small>'
        state='기존 강의' if k not in supplement else '기존 강의 · 비교만'
    else:
        go='별도 수업 미확인'
        why=next((e['check'] for e in ep if e['key']==k),checks[k])
        state='새 노트' if k[0] in '67' else '미연결'
    tag='<a class="pill" href="#ep-'+supplement.get(k,k)+'">'+state+' →</a>' if state!='기존 강의' else '<span class="done">연결 확인</span>'
    if k in supplement:
        tag='<a class="done" href="#ep-'+supplement[k]+'">기존 강의 · 비교만</a>'
    links.append('<tr><td class="num">'+num+'</td><td><a href="'+n['wiki']+'" target="_blank" rel="noopener">'+attr(t)+' ↗</a></td><td>'+go+'</td><td>'+why+'</td><td>'+tag+'</td></tr>')
shots=sum(len(e['scenes']) for e in ep)
raw=(HERE/'review.html').read_text(encoding='utf8')
raw=raw.replace('@@BOOK@@',attr(book['bookTitle'])).replace('@@LAST@@',attr(notes['7.4']['topic']))
preview=BASE/'review'/'6.1-opening.mp4'
raw=raw.replace('@@ROWS@@',''.join(links)).replace('@@SCRIPTS@@',json.dumps(ep,ensure_ascii=False).replace('</','<\\/')).replace('@@COUNT@@',str(shots)).replace('@@ASSETS@@',str(len(assets))).replace('@@SAMPLE@@','<a class="sample" href="review/6.1-opening.mp4">6.1 도입부 시안 재생 ↗</a>' if preview.exists() else '')
excerpt=BASE/'review/6.1-placement/6.1.captioned.mp4'
raw=raw.replace('@@EXCERPT@@','　<a href="review/6.1-placement/6.1.captioned.mp4" class="placement">카메라와 공 배치 · 45초 ↗</a>' if excerpt.exists() and not times else '')
if times:
    raw=raw.replace('<a class="sample" href="review/6.1-opening.mp4">6.1 도입부 시안 재생 ↗</a>', '<a href="#ep-6.1" style="margin-left:12px;color:#105b50;font-weight:bold">6.1 장면별 재생 ↓</a>')
if (BASE/'review/6.1-assembly/verification.json').exists():
    assets61='<section style="border-left:4px solid #105b50;padding:8px 17px;margin-bottom:24px;background:#fff"><strong>6.1 첫 블루프린트 · 전체 검수본 · 5분 23초</strong><p style="margin:7px 0;color:#105b50;font-weight:bold;text-decoration:underline">'+ '　'.join('<a href="review/6.1-assembly/6.1.'+ext+'">'+title+' ↗</a>' for ext,title in [('captioned.mp4','자막본 재생'),('clean.mp4','무자막본'),('ko.srt','한국어 SRT'),('en.srt','영어 SRT')])+'</p><small>30장면 · 1080p60. 도입과 복습은 UE 5.8에서 C++로 재현한 비교 시연입니다. 6.1 실습에서 공은 고정되어 있고, 비교 시연에는 6.2의 움직임을 더했습니다.</small></section>'
    raw=raw.replace('<div class="stats">',assets61.replace('6.1 첫 블루프린트',attr(notes['6.1']['topic']))+'<div class="stats">')
elif (BASE/'review/6.1-wiki-cut/verification.json').is_file():
    assets61='<section style="border-left:4px solid #e6b62f;padding:8px 17px;margin-bottom:24px;background:#fff"><strong>6.1 전체 검수용 · 5분 23초</strong><p style="margin:7px 0;color:#105b50;font-weight:bold;text-decoration:underline">'+ '　'.join('<a href="review/6.1-wiki-cut/6.1.'+ext+'">'+title+' ↗</a>' for ext,title in [('captioned.mp4','자막본 재생'),('clean.mp4','무자막본'),('ko.srt','한국어 SRT'),('en.srt','영어 SRT')])+'</p><small>30장면 · 1080p60. 시작과 복습에 같은 720p 위키 시연을 원본 크기로 넣었습니다. 실습 재촬영 전 검수용입니다.</small></section>'
    raw=raw.replace('<div class="stats">',assets61+'<div class="stats">')
(BASE/'index.html').write_text(raw,encoding='utf8')
if times and (master/'decoded-qa.json').is_file() and (master/'asr.json').is_file():
    qa=read(master/'decoded-qa.json')
    asr=read(master/'asr.json')
    if (qa['sha256']==asr['sourceSha256']==proof['files']['6.1.captioned.mp4']['sha256']
            and len(asr['items'])==30 and qa['cueCount']==150
            and not qa['video']['anomalies'] and not qa['video']['blankFrames']):
        from assemble61 import status
        status('6.1 검수본 · 5분 23초 · 1080p60 · 사용자 검수 대기. 도입과 복습은 UE 5.8에서 C++로 재현했습니다. 영상 2개의 전체 디코딩, 한영 자막 150쌍의 타이밍 검사, 30장면 음성 인식 완료.',True)
(BASE/'review/asset-audit.json').write_text(json.dumps(assets,ensure_ascii=False,indent=2),encoding='utf8')
print('shots',shots,'unique assets',len(assets),'episodes',len(ep),'videos',sum(a.endswith('.mp4') for a in assets))
for e in ep:print(e['key'],len(e['scenes']),e['scenes'][0]['path'])
