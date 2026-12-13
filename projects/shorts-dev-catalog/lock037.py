from pilot037 import *
import numpy as np
import narrate
import pilot037 as driver

pre='dce38306cd0701ae324899af81ca6778dd1502e6e6a2e88ebd7c7e5842113f38'
tested='beat037-a509ad8f832c1f6d'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='3b941f3e1a0fe4b1ebda10e0523c91f48d07b12546a832061e3e346dc6b658d3'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogBeat037.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot037.py') and sha(P/'score037.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==56 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

import csv
from PIL import Image
def measure():
    folder=W/tested
    log=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    def lamps(i):
        r,g,b=np.asarray(Image.open(folder/f'{i:05}.png').convert('RGB'))[:275 if i<16 else 367].transpose(2,0,1)
        return int(((r>206)&(g>154)&(b<104)).sum())
    events=[]
    for i,at in [(5,8),(11,24),(20,0),(32,0),(47,0)]:
        counts=[lamps(i-1),lamps(i)]
        movement=[float(log[j]['nose']) for j in (i-1,i)]
        assert counts[0]==0 and counts[1]>4200 and movement[0]<at==movement[1]
        events.append(dict(frame=i,tick=int(log[i]['tick']),lampPixels=counts,nose=movement))
    for i in [19,20]:
        assert len({sha(folder/f'{j:05}.png')for j in [i,i+12,i+27]})==1
    return dict(checked=len(log),crossings=events,sameApproach=True)
def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(37);p=read(P/'drafts/037-framing.json')
    assert sha(P/'drafts/037-framing.json')==pre
    win=root/'windows-639345231709b718.json';frames=read(win)
    assert sha(win)==cfg['game'] and frames['photo']==sha(win.with_suffix('.jpg')) and frames['scale']=='1/1000'
    survey=read(P/'trials/037-game-survey.json');source=survey['source']
    assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['config']['header']['source']
    assert survey['credit'] in p['notes']
    selection={}
    for event in frames['items']:
        key=event['shot'];spec=p['gameCandidates'][key]
        first,last=event['rangeMs']
        assert spec['rangeSeconds']==[first/1000,last/1000]
        pts=event['pts']
        assert pts and pts[0]==first and 0<last-pts[-1]<=17
        assert all(y-x in (16,17) for x,y in zip(pts,pts[1:]))
        selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first/1000,end=last/1000,
           cuts=[dict(window=key,viewport=[490,180,900,900],pts=pts)],observation=spec['observation'],
           localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
        '차 뒤를 따라간다. 파란 문과 보라색 문을 통과하는 120, 240프레임에 양쪽 등이 켜진다.',
        '옆에서 본 차 앞쪽이 60프레임에 체크무늬에 닿는다. 세 등이 회색에서 노란색으로 바뀐다. 같은 주행을 두 번 쓴다.',
        '직전 비교와 도착 전후 두 프레임이 일치한다. 통과한 뒤에도 차는 계속 달린다.',
        '같은 속도로 두 초 더 달린다. 180프레임의 차와 신호등이 앞선 두 실험의 60프레임과 같다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogBeat037.Run · 1080×1080 · 60 fps',settings='초속 8미터 · 후방 추적과 측면 직교 · 두 문과 결승선')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(37,p,inventory())==read(P/'trials/037-input.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/037.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(37)
    plate=root/(tested+'.jpg')
    rec=dict(n=37,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot037.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(0,'출발'),(5,'파란 문'),(11,'보라색 문'),(19,'통과 직전'),(20,'등 점등'),(32,'같은 도착'),(46,'한 마디 뒤'),(47,'늦은 도착')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='같은 차와 서로 다른 음악'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='트랙매니아 주행')],
       rejected=[],observation='시점 두 개와 다섯 번의 점등을 확인했다. 화면 위의 잘린 순위표를 피하도록 실영상 범위를 아래로 옮긴다.',
       remaining='음성 검수, 본 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/037.json',rec);print(h)
if __name__=='__main__':lock()
