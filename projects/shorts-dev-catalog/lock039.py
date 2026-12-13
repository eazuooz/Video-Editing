import pilot039 as driver
from pilot039 import *
import narrate
import numpy as np

tested='bell039-35e0534d1ff66433'
pre='1172c9ef30db9d1be8804a74ed86985f9ce49d1c8cc0d7eef61bdbb607cc14e0'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='f709beba3c14e7c6fe192ca6735de933fb6edce0a2be051177374c0db0aadceb'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogBell039.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot039.py') and sha(P/'score039.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==98 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    counts=[]
    for j,row in enumerate(rows):
        with Image.open(W/tested/f'{j:05}.png')as im:rgb=np.asarray(im).astype(int)
        for lead in ('rst' if int(row['view']) in [2,3,4] else 'r'):
            a,b=[round(float(row[lead+k])) for k in 'xy']
            r,g,v=rgb[b-21:b+21,a-21:a+21].transpose(2,0,1)
            counts.append(int(((r>168)&(g>130)&(v<95)).sum()))
    assert min(counts)>240
    return dict(samples=len(counts),leastGold=min(counts),readerX=[float(rows[35][k]) for k in ('rx','sx','tx')],lastX=float(rows[68]['rx']))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(39)
    draft=P/'drafts/039-study.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/039-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/039-game-survey.json')['source']
    selection={}
    for k,v in info['sourceSeconds'].items():
        a,z=v['candidate']
        coords=study['shots'][k]
        assert coords['crop']==v['crop']
        pts=[ts for ts in coords['pts'] if a*256<=ts<z*256]
        assert pts==list(range(a*256,z*256,256))
        assert p['gameCandidates'][k]['rangeSeconds']==[a/60,z/60]
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a/60,end=z/60,
            cuts=[dict(window=k,viewport=[420,0,1080,1080],pts=pts)],observation=v['observed'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
     '분홍 턱으로 뛰는 주자와 술래의 위치가 다르다. 방울이 원 밖에서 안으로 들어올 때 테두리가 켜진다.',
     '세 줄에서 같은 시점의 방울이 지연을 더하자 60, 40, 0센티 위치로 벌어진다.',
     '누른 순간 술래가 보던 위치를 고정하고 서버의 위치가 40에서 60센티로 바뀐다.',
     '같은 입력을 다시 보면서 서버의 현재 위치를 유지한다. 가운데 줄에 원 안 과거 기록을 함께 표시한다.',
     '방울이 모퉁이를 돌아간 뒤 결과가 온다. 100밀리초 늦춘 경우에는 남겨 둔 과거의 방울도 원 밖이다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        if s['shot']=='D1':s['change']='분홍 턱으로 향하는 주자에게 방울을 달고 술래 앞에 반경 30센티의 판정 원을 놓는다.'
        if s['shot']=='D3':s['change']='한 장면의 세 시각 중 맨 아래 술래가 본 화면을 고정하고, 나머지 두 줄은 50밀리초 더 진행한다.'
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogBell039.Run · 1080×1080 · 60 fps',settings='시점별 직교 투영 · 실험 시계 1ms · 반지름 300mm')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(39,p,inventory())==read(P/'trials/039-framing.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/039.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(39)
    plate=root/(tested+'.jpg')
    rec=dict(n=39,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot039.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(0,'주자'),(14,'원 중심'),(35,'위치 세 개'),(44,'도착'),(60,'과거 기록'),(68,'진행'),(78,'모퉁이'),(93,'늦은 버튼')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='방울의 위치를 비교하는 다섯 실험')],
       rejected=['bell039-a707cae0d62e02a6'],observation='첫 시험에서 오른쪽 주자가 잘렸다. 시야를 넓혀 방울과 달리는 인물이 함께 보이도록 하고 달리기 방향도 바로잡았다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/039.json',rec);print(h)
if __name__=='__main__':lock()
