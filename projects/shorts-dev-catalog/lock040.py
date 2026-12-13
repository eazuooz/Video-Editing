import pilot040 as driver
from pilot040 import *
import narrate
import numpy as np

tested='jump040-a8d589c9e7c4ae1d'
pre='a1e2d30b138f2d661e3faafe84dad75eed5f2fb77d2bcd6c1090212eb48e1a66'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='cb632cc0673b314339b339a9d8de761dba91d6bc523c3339fb53b61ea710b8e1'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogJump040.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot040.py') and sha(P/'score040.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==163 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    counts=[]
    for j,row in enumerate(rows):
        with Image.open(W/tested/f'{j:05}.png')as im:rgb=np.asarray(im).astype(int)
        for lead in ('a','b'):
            a,b=[round(float(row[lead+k])) for k in 'xy']
            r,g,v=rgb[b-16:b+16,a-16:a+16].transpose(2,0,1)
            counts.append(int(((r>170)&(g>112)&(v<103)).sum()))
    assert min(counts)>115,min(counts)
    get=lambda j:[float(rows[j][k]) for k in ('ax','ay','bx','by')]
    return dict(samples=len(counts),leastGold=min(counts),apex=get(102),sameJumpHeight=get(109),corrected=get(147))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(40)
    draft=P/'drafts/040-study.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/040-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/040-jump-study.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][k]
        assert sha(root/coords['review'])==coords['sha256']
        assert sha((root/coords['review']).with_suffix('.'+k+'.jpg'))==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/1000 and z==(pts[-1]+17)/1000 and len(pts)==len(coords['pixels'])
        assert all(z<=s or a>=t for s,t in info['notReused'])
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=k,viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
      '주황 선수의 노란 점이 초록 칸 직전에, 하늘색 선수의 노란 점이 초록 칸 너머에 닿는다.',
      '처음에는 멈추는 위치가 같다. 반대를 눌렀을 때 아래 점이 먼저 멈춘다.',
      '놓는 쪽의 발밑 점은 낮은 선 아래, 계속 누른 쪽의 발밑 점은 선 위까지 올라간다.',
      '같은 시각에 같은 높이에서 가로로 찍힌 점의 간격이 달라진다. 바닥에는 동시에 닿는다.',
      '같은 출발에서 정점 이후에 아래쪽의 점 간격만 줄어든다. 아래 노란 점이 초록 칸에 들어온다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogJump040.Run · 1080×1080 · 60 Hz simulation',settings='직교 카메라 13도 · 두 줄의 동일 눈금 · 6단계마다 점 표시')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(40,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/040.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(40)
    plate=root/(tested+'.jpg')
    rec=dict(n=40,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot040.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(0,'출발'),(14,'두 착지'),(45,'제동'),(75,'높이'),(102,'정점'),(109,'거리'),(147,'공중 감속')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='두 선수가 달리고 뛰는 다섯 가지 실험')],
       observation='주황색과 하늘색 선수의 기준점이 초록 칸에 닿는 순간을 대조했다. 도약은 60단계 기준으로 계산하고 설명 중 정지와 느린 관찰을 구분한다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/040.json',rec);print(h)
if __name__=='__main__':lock()
