from pilot036 import *
import numpy as np
import narrate
import pilot036 as driver

pre='34dfa7bf32a95766238f43e522db53a9b4736fa149bb39137134ceb8d866463b'
tested='fork036-915f6e100f4480ca'
prior=['fork036-02811e00fa152141', 'fork036-63045dbfc2ceb3df', 'fork036-228f5c6633f8b445']
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='0c690fdf45cb03c6f343c36cab57af8dd9009b90a7f67fbb3211ff0560936889'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogFork036.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot036.py') and sha(P/'score036.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==68 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

import numpy as np, csv
from PIL import Image
def pxstats(folder):
 def pic(i):return np.asarray(Image.open(folder/f'{i:05}.png'),dtype=np.int16)
 def diff(i,j,box):
  x0,y0,x1,y1=box
  return int((np.max(np.abs(pic(i)-pic(j))[y0:y1,x0:x1],axis=2)>3).sum())
 def yellow(i):
  r,g,b=np.moveaxis(pic(i)[:315,412:668],-1,0)
  return int(((r>182)&(g>106)&(b<114)&(g>.54*r)).sum())
 def paths(i):
  r,g,b=np.moveaxis(pic(i)[:564],-1,0)
  strip=((r>205)&(g>155)&(b<97)).sum(axis=0)
  edges=(strip>8).astype(int)
  starts=np.where(np.diff(np.r_[0,edges])>0)[0]
  return [int(x)for x in starts]
 rec=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
 return dict(flagChange=[diff(i,j,rect) for i,j in [(5,6),(7,8)] for rect in [(0,0,540,1080),(540,0,1080,1080)]],
             towerLamp=[yellow(16),yellow(17)],lightArea=diff(18,19,(140,430,426,914)),
             chestArea=[diff(i,j,(670,260,1080,800))for i,j in [(31,32),(31,34),(34,35)]],
             fourExits=paths(51),bridgeX=[[round(float(rec[i][k]),2)for k in ['x','x2','y','y2']]for i in (59,63,64,65)])

def measure():
    values=[]
    for parent,suffix in zip(prior,['visibility','edges','path'],strict=True):
        doc=read(root/(parent+'.json'))
        assert doc['inputs']['source']==sha(P/f'drafts/CatalogFork036-before-{suffix}.cs.txt')
        assert doc['inputs']['score']==read(root/(tested+'.json'))['inputs']['score']
        assert all(sha(W/parent/f)==s for f,s in doc['frames'].items())
        values.append(pxstats(W/parent))
    stat=pxstats(W/tested)
    assert all(v['flagChange']==[8685,0,8685,8685] for v in [*values,stat])
    assert values[0]['chestArea'][0]>5000 and values[1]['chestArea'][0]==12
    assert stat['towerLamp'][0]>4000 and stat['towerLamp'][1]==0
    assert stat['chestArea'][:2]==[0,0] and stat['chestArea'][2]>14000
    assert stat['lightArea']>10000 and len(stat['fourExits'])==4
    a,b,c,d=stat['bridgeX']
    assert a[1]-a[0]>350 and b[0]<540<b[1] and b[0:2]==c[0:2]==d[0:2] and b[2]>c[2]>d[2]
    return dict(checked=68,previous=values,current=stat)
def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(36);p=read(P/'drafts/036-framing.json')
    assert sha(P/'drafts/036-framing.json')==pre
    win=root/'windows-4f6ded092f369f9a.json';frames=read(win)
    assert sha(win)==cfg['game'] and frames['photo']==sha(win.with_suffix('.jpg')) and frames['scale']=='1/15360'
    survey=read(P/'trials/036-game-survey.json');source=survey['source']
    assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['header']['video']
    assert survey['credit'] in p['notes']
    selection={}
    for event in frames['items']:
        key=event['shot'];spec=p['gameCandidates'][key]
        first,last=event['rangeMs']
        assert spec['rangeSeconds']==[first/1000,last/1000]
        pts=event['pts']
        assert pts and pts[0]*1000==first*15360 and (pts[-1]+512)*1000==last*15360
        assert all(y-x==512 for x,y in zip(pts,pts[1:]))
        selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first/1000,end=last/1000,
           cuts=[dict(window=key,viewport=event['viewport'],pts=pts)],observation=spec['observation'],
           localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
    '대칭 정원의 두 길은 각각 약 19.35미터다. 왼쪽 깃발을 물들인 뒤 같은 면적의 빨간색이 오른쪽으로 옮겨진다. 보행자는 갈림길 앞에 있다.',
    '굽은 길 너머에서 보이던 등대의 노란 불빛이 나무 뒤로 사라진다. 등불이 왼쪽 바닥을 비추고 꺼진 뒤 흰 새가 왼쪽으로 날아간다.',
    '위에서 내려다보면 상자가 보인다. 원래 구도에서는 완전히 가려진다. 입구로 옮기면 상자와 걸어가는 인물, 같은 자리에 등장하는 보라색 골렘을 확인할 수 있다.',
    '네 곳으로 갈라지는 끝을 표시한 뒤 두 길을 연결한다. 주황색 옷과 파란색 옷을 입은 두 사람이 서로 다른 길을 달려 같은 다리를 건넌다. 마지막에는 빨간 발판이 발 앞에 보인다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogFork036.Run · 1080×1080 · 60 fps',settings='같은 정원 · 직교 시점 · 색, 움직임, 가림, 합류 비교')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(36,p,inventory())==read(P/'trials/036-input.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/036.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(36)
    plate=root/(tested+'.jpg')
    rec=dict(n=36,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot036.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(5,'중립'),(6,'왼쪽'),(8,'오른쪽'),(16,'등대'),(17,'가림'),(19,'등불'),(26,'새'),(33,'상자 위치'),(34,'가려진 상자'),(35,'입구로 이동'),(45,'도전'),(51,'네 곳'),(59,'두 경로'),(64,'다리 위'),(67,'도약판')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='갈림길 정원'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='미러스 엣지의 지붕과 탑')],
       rejected=[dict(key=f,sha256=sha(root/(f+'.json'))) for f in prior],
       observation='첫 촬영에서는 수관 아래에 상자가 일부 보이고 바깥쪽 출구가 나무에 가렸다. 울타리와 수관 위치를 바꾸고 시점 이동으로 상자를 먼저 확인하게 했다. 두 번째 촬영의 잔여 화소를 제거한 뒤 울타리가 오른쪽 길을 막던 문제를 찾아 길 밖으로 옮겼다. 같은 가림과 배우의 옷 색, 다리 통과를 다시 확인했다.',
       remaining='음성 검수, 본 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/036.json',rec);print(h)
if __name__=='__main__':lock()
