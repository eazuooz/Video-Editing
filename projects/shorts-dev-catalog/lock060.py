import pilot060 as driver
from pilot060 import *
import narrate
import numpy as np
import score060

tested='clock060-d492e0397aea2b8b'
pre='44eafe1919fccb079e76165feeb0872dcc95c554fb267d4b6a1d5ea77f295cc1'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='cff513ad946cba12a7a7c3fdf48255151b1aa5c38f84c8a119189bb3f9c4e866'
    assert cfg['model']==sha(P/'streams060.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogStreams060.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot060.py') and sha(P/'score060.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==578 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def numbers(s):
    i=s['id'];v=s['view'];n=s['cursor']
    if v in (1,8) and i>=5:
        for j in range(4):yield 192+232*j,719,j+1,1.02
        if i==5:yield 888,534,4,1.08
    if v==2:yield 540,328,s['counters'],1.36
    if v==4 and i>=27:
        for j,x in enumerate((310,770)):
            if i==30:yield x-85,705,2 if j==0 else s['slot'],.86
            else:yield x,704,1 if j==0 else s['seed'],1.03
    if v in (3,6,7,9):
        first=s['high'][:2]
        second=s['low']
        if v==3:
            if i<21:first=first[:n]
            second=second[:n] if i==22 else []
        elif v==7:
            first=[second[j]for j in (0,2)if n>j]
            second=second[1:2] if n>=2 else []
        else:
            second=second[:n]
        for y,values in ((365,first),(749,second)):
            for j,value in enumerate(values):yield 344+226*j,y,value,.66

def bar_samples(x,y,digit,scale):
    masks=('abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg')
    for ch,(dx,dy) in zip('abcdefg',[(0,-50),(25,-25),(25,25),(0,50),(-25,25),(-25,-25),(0,0)],strict=True):
        yield round(x+dx*scale),round(y+dy*scale),ch in masks[digit]

def measure():
    folder=W/tested
    stats=(folder/'geometry.txt').read_text('utf8').strip()
    assert stats.splitlines()==['1331,782,0.329657','73,68,0.500000']
    count=0;ends={};ink=511;off=0;dots=0
    for j,s in enumerate(pilot_rows()):
        with Image.open(folder/f'{j:05}.png')as im:
            for x,y,digit,factor in numbers(s):
                for tx,ty,on in bar_samples(x,y,digit,factor):
                    r,g,b=im.getpixel((tx,ty))[:3]
                    assert (r+g>=330)==on,(j,x,y,digit,tx,ty,on,r,g,b)
                    if on:ink=min(ink,r+g)
                    else:off=max(off,r+g)
                count+=1
            if s['view']==2:
                for k in range(8):
                    r,g,b=im.getpixel((240+(k%4)*200,575+(k//4)*197))[:3]
                    assert (g>120)==(k<s['counters']),(j,k,r,g,b)
                    dots+=1
            if s['tick']==score060.TICKS[s['id']]:
                ends[str(s['id'])]=dict(values=[x[2]for x in numbers(s)],cursor=s['cursor'],prize=s['prize'],seed=s['seed'],slot=s['slot'])
    assert ends['15']['values']==[8] and ends['16']['values']==[3]
    assert ends['22']['values']==[2,4,2,4] and ends['30']['values']==[2,4]
    assert ends['45']['values']==[2,4,2,4,3] and ends['45']['prize']==3
    assert ends['50']['values']==[2,4,2] and ends['50']['prize']==4
    assert ends['56']['prize']==1 and ends['56']['slot']==4
    assert ends['61']['values']==[2,4,2,4,3] and ends['61']['prize']==3
    return dict(samples=len(pilot_rows()),numbers=count,barPixels=count*7,dotPixels=dots,litMinRG=ink,darkMaxRG=off,geometry=stats,ends=ends)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(60)
    draft=P/'drafts/060-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/060-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/QA1nTTxS46w/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==15360 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*15360)<=pts<round(z*15360)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        assert len(seq)==len(set(seq))==v['frames']==round((z-a)*60)
        assert len(set(pixels))==len(seq)
        assert seq==list(range(round(a*15360),round(z*15360),256))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==2412
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '왕관이 상자에서 떠오른다. 왼쪽 안내점은 함께 위로 올라간다. 네 번호와 보상을 차례로 보고 4번의 왕관을 꺼낸다.',
        '구슬 하나를 둘, 넷, 여덟까지 늘린다. 노란 다섯 개가 차례로 사라지면 남은 세 구슬과 숫자 3이 일치한다.',
        '첫 줄에 2번 보석과 4번 왕관을 보인다. 같은 시작 수로 두 번째 줄을 채우면 순서가 그대로 맞는다.',
        '같이 돌던 시계 두 개가 1에 멈춘다. 오른쪽만 한 칸 더 가면 첫 뽑기가 왼쪽 2번 보석과 오른쪽 4번 왕관으로 갈린다.',
        '같은 시작에서 시간이 지나면 계산이 진행된다. 마지막 칸의 다른 색은 예시다. 다음 세대는 달력과 시계, 시작 전의 경과를 더한다.',
        '보물과 효과가 한 순서를 쓰면 2번 보석 다음에 4번은 효과가 가져가 별이 된다. 다음 상자에서 3번 진주가 나온다.',
        '상자와 별로 줄을 분리한다. 아래쪽에서 반짝임이 2를 받아도 위는 2번 보석 하나다. 위의 다음 칸에 4번 왕관이 돌아온다.',
        '네 번호를 그대로 두고 사과와 왕관만 옮긴다. 똑같은 네 번째 칸에서 사과가 올라온다.',
        '두 줄의 뽑기 결과를 나란히 놓았다. 셋 중 가운데에 효과를 넣은 쪽만 진주로 끝난다. 뽑기 순서와 목록이 모두 중요하다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogStreams060.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 시계와 구슬 · 순서와 보상 목록의 독립 비교')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(60,p,inventory())==info['checks']
    guide=root/'clock-guide-cff513a8d3a66ae6/frames.json'
    assert sha(guide)=='438af36b9a6ce9a23bc7430c42eb300ccf9c29c156ac6724e68ced8ec18e6725'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid060.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==185
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/060.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(60)
    plate=root/(tested+'.jpg')
    prev=root/"clock060-4184f1dcac0f2ea5-attempt.json"
    oldguide=root/"clock-guide-cff513a471526218/frames.json"
    initial=W/"clock060-4184f1dcac0f2ea5"
    changed=[i for i in range(578)if sha(initial/f'{i:05}.png')!=sha(W/tested/f'{i:05}.png')]
    assert changed==list(range(28))
    assert (metrics['numbers'],metrics['barPixels'],metrics['dotPixels'])==(1151,8057,664)
    rec=dict(n=60,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot060.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(22,'상자와 왕관'),(51,'네 번째 보상'),(79,'두 배'),(120,'구슬 여덟 개'),(139,'구슬 세 개'),(209,'같은 출발'),(239,'같이 멈추기'),(261,'오른쪽 한 칸'),(281,'보석과 왕관'),(340,'색 차이의 예'),(368,'시작 조건'),(406,'효과가 4 사용'),(429,'3번 진주'),(457,'효과만 추첨'),(477,'왕관 복원'),(494,'자리 교환'),(524,'4번 사과'),(567,'선택 순서 비교')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='시작 숫자, 보물과 효과, 목록의 차이')],
       observation='첫 시험에서 왕관이 안내점을 가린 두 장을 발견했다. 안내점이 물건 왼쪽을 따라가도록 고쳐 28장만 달라졌다. 새 578장과 숫자 1151개 및 구슬 664칸을 대조했다. 안내 표본 185장을 살피고 구슬의 수보다 먼저 나온 설명과 효과를 분리하는 답을 조정해 달라진 일곱 장의 표를 다시 확인했다.',
       previous=dict(attempt=prev.name,sha256=sha(prev),hidden=[20,21],changed=changed,guide=oldguide.relative_to(root).as_posix(),guideSha=sha(oldguide)),
       execution='두 번째 실행의 바깥 세션은 -1을 보고했다. Unity 정상 종료 로그, done 파일, 578장, trace와 해시가 일치하고 독립 검사가 통과했다. 촬영을 반복하지 않았다.',
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/060.json',rec);print(h)
if __name__=='__main__':lock()
