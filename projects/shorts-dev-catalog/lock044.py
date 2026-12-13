import pilot044 as driver
from pilot044 import *
import narrate
import numpy as np

tested='lobby044-76f5e1a326df0943'
pre='990a737742da80c30adb4d99f27c2e8a5f14d57d4581a86b7562dbe1b63cf26a'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='5b35ce21152c552338689aaa139e605b81418ac2c1b199025bd602e79cd3e78d'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogLobby044.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot044.py') and sha(P/'score044.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==115 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    counts=[]
    for j,row in enumerate(rows):
        with Image.open(W/tested/f'{j:05}.png')as im:rgb=np.asarray(im).astype(int)
        if int(row['id']) in (9,10):continue
        x,y=[round(float(row[k])) for k in ('bx','by')]
        r,g,b=rgb[y-48:y+48,x-48:x+48].transpose(2,0,1)
        counts.append(int(((r>190)&(g>190)&(b>178)).sum()))
    assert min(counts)>60,min(counts)
    byId={int(row['id']):[float(row[k]) for k in ('ax','ay','bx','by')] for row in rows}
    assert byId[17][3]<byId[18][3]<byId[19][3]
    assert byId[23][2]>byId[23][0]>byId[24][2]>byId[25][2]
    assert byId[33][0]>byId[33][2]>540>byId[34][2]>byId[34][0]
    assert byId[41][1]<byId[40][1] and byId[43][3]<byId[42][3]
    assert byId[46][0]==byId[46][2]<byId[45][0]
    return dict(count=len(rows),brightCarPixels=min(counts),emptySeatCues=[9,10],ends={str(i):v for i,v in byId.items()})

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(44)
    draft=P/'drafts/044-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/044-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/044-game-survey.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][v['survey']]
        assert sha(root/coords['review'])==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/1000 and 0<round(z*1000)-pts[-1]<=17
        assert len(pts)==len(set(coords['pixels']))==v['frames']
        assert all(y-x in (16,17) for x,y in zip(pts,pts[1:]))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=v['survey'],viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=['네 대가 전진하는 출발선과 달리 가상 대기실에서는 빨간 차가 막대 뒤에 남는다. 행동 조건은 다른 예시로 넣는다.', '오른쪽 자리가 비어 있다가 주황색 차가 들어와 차단기 앞에 선다. 50점 초과 표시와 등급 안내가 필요하다.', '같은 점수에서 출발한 노란 차가 녹색 곡선을 따라 오른쪽 아래로 내려간다. 가로축은 상대와의 격차이고 세로축은 기대 득점이다.', '같은 기준선에서 세 차가 오른쪽, 왼쪽, 더 멀리 왼쪽으로 차례로 움직인다. 점수 변동량을 따로 단다.', '위쪽의 넓은 띠와 아래의 좁은 띠를 비교한다. 두 차가 동시에 오른쪽으로 움직인다. 패배 예에서는 방향을 바꾼다.', '먼저 들어온 두 차를 청록색으로 묶고 오른쪽 차에 금색 표시를 띄운다. 다른 두 대가 맞은편 차로에 함께 들어온다.', '위쪽은 초록색 차가 뒤늦게 들어오고 아래쪽은 먼저 왔던 주황색 차가 입장한다. 마지막은 양쪽 모두 세 자리뿐이다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogLobby044.Run · 1080×1080 · sampled teaching poses',settings='직교 시점 54도 · 폭 16.2 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(44,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/044.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(44)
    plate=root/(tested+'.jpg')
    rec=dict(n=44,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot044.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(11,'지연'),(27,'점수'),(46,'기대 득점'),(61,'패배'),(77,'추정 폭'),(94,'동반 신청'),(102,'고정'),(110,'확장'),(114,'인원 부족')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='경주차와 대기 조건 비교')],
       observation='7개 실험의 시험 촬영 115장을 확인했다. 모형 점수와 차의 위치, 정지선, 화면 여백을 대조했다. 행동 점수와 지연은 서로 다른 사례로 표시한다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/044.json',rec);print(h)
if __name__=='__main__':lock()
