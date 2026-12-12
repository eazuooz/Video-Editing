"""Compare local review HTTP responses with the exact encoded files."""
from urllib.request import Request, urlopen
from collection_check import receipt
from collection_review import index
from collection_clock import *
from collection_edits import FLEX

URL='http://127.0.0.1:9354/'
def fetch(key,tail=False):
    with urlopen(Request(URL+key,headers={'Range':'bytes=-512' if tail else 'bytes=0-511'}),timeout=20) as r:
        assert r.status==206 and r.headers.get('Content-Range'),key
        return r.read()
def duration(frames):
    t=round(frames/60)
    return f'{t//60}:{t%60:02d}'
def verify():
    with urlopen(URL+'index.json') as r:catalog=json.load(r)
    assert catalog==index() and all(x['ready'] for x in catalog)
    assert tuple(x['id'] for x in catalog)==EPISODES
    with urlopen(URL) as r:script=r.read().decode().split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check'],input=script.encode(),check=True)
    data=[];table=[]
    for card in catalog:
        ep=card['id'];s,w,o=route(ep);q=load(o/'checks.json');r=load(receipt(ep))
        assert q['receipt']==sha(receipt(ep)) and q['decodedBoth'] and not q['nearBlackSamples']
        assert q['duration']==card['duration'] and q['manualCues']>0
        if ep in REMAIN:assert r['editHash']==sha(w/'edit.json')
        else:assert r['videoStreamPreserved']
        assert len(r['hashes'])==4
        for name in ('captioned.mp4','clean.mp4','ko.srt','en.srt','shots.jpg'):
            path=w/'qa/shots.jpg' if name=='shots.jpg' else o/(ep+'.'+name)
            if name!='shots.jpg':assert sha(path)==r['hashes'][path.name]
            with path.open('rb') as f:
                assert fetch(ep+'/'+name)==f.read(512)
                if name.endswith('.mp4'):
                    f.seek(-512,2)
                    assert fetch(ep+'/'+name,True)==f.read()
        flexible=int(ep[2:]) in FLEX
        if not flexible:assert q['gameFrames']==round(q['bodyFrames']*.6)
        ref=URL+'#'+ep
        data.append(dict(**q,url=ref,title=card['topic']+' | '+card['title'],chapters=len(card['chapters']),
            flexibleRatio=flexible,hashes=r['hashes'],reviewFolder=o.relative_to(ROOT).as_posix()))
        table.append(f"| [D{ep[2:]}]({ref}) | {card['topic']} | {duration(q['clockFrames'])} | {q['gamePercentage']:.1f}% | {len(card['chapters'])} | {q['manualCues']} |")
    total=sum(x['clockFrames'] for x in data)
    save(HERE/'collection-review-20261212.json',dict(asOf='2026-12-12',fps=60,frameSize=[1920,1080],reviewOnly=True,
         totalFrames=total,shots=sum(x['shots'] for x in data),episodes=data))
    report=['# 디자인 세부 18편 · 통합 검수본','',
       f'[연속 재생]({URL}) · 총 {duration(total)} · 1920×1080 · 60fps · 사용자 검수 대기','',
       '영상별로 자막본, 무자막본, 한영 SRT와 장면 모음을 열 수 있다. 검수 표시는 현재 브라우저에 저장한다.','',
       '| 순서 | 주제 | 분·초 | 본편 게임 | 챕터 | 자막 구간 |','|---|---|---:|---:|---:|---:|',*table,'',
       '브랜드 도입 2초와 엔딩 10초를 제외했다. D09·14·17·18은 시연 전체를 보여 주는 데 필요한 시간을 반영했다.','',
       'D01·02·05는 영상 스트림을 보존해 다시 믹싱했다. D03은 6장 첫 구절을 보완한 녹음으로 자막을 다시 정렬했다. D06의 짧은 반복을 걷어 내고 D17은 문 앞부터 도착 지점까지 실시간으로 이어 붙였다.','',
       '두 영상 전체 디코딩, 문단별 파형 정렬, 장면별 샘플, 자막 구간 및 파일 해시, HTTP 구간 재생을 검사했다. 사람의 전 구간 청취와 최종 공개 승인은 남아 있다.','',
       '## 다시 실행하기','',
       'D 드라이브의 기존 음성, 실측 타이밍, 게임 자료와 Unity 캡처가 필요하다. 이 폴더에서 프로젝트 음성 가상환경의 Python으로 실행한다.','',
       '    python -B collection_batch.py','    python -B collection_review.py 9354','',
       '일부만 갱신하려면 collection_batch.py DS06 DS17처럼 회차를 지정한다. 서버가 열려 있을 때 별도 터미널에서 python -B collection_report.py를 실행하면 검수 기록을 갱신한다.']
    (HERE/'collection-review-20261212.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    print('verified',len(data),duration(total),'shots',sum(x['shots'] for x in data),'max ms',max(x['maxDifferenceMs'] for x in data))
if __name__=='__main__':verify()
