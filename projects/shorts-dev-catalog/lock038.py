from pilot038 import *
import numpy as np
import narrate
import pilot038 as driver

pre='bef24f74894365b56a8c4889d9acf0f152e1513878d19342dc64ff24140b8b97'
tested='cloud038-cac329c3d3e9d9ef'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='63ada55e3e31a584ff691db4f2378a9d3ddff5748dfb1a01a97a06a8f93b297e'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCloud038.cs.txt')
    assert cfg['shader']==sha(editor/'Cloud038.shader')==sha(P/'Cloud038.shader.txt')
    assert cfg['driver']==sha(P/'pilot038.py') and sha(P/'score038.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==116 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    def data(j):
        with Image.open(W/tested/f'{j:05}.png')as im:return np.asarray(im.convert('RGB')).astype(float)
    src,after=data(10),data(11)
    counts=[]
    for img,loc in ((src,540),(after,360)):
        r,g,b=img[566:607,loc+12:loc+93].transpose(2,0,1)
        counts.append(int(((r>175)&(g<144)&(b<130)).sum()))
    assert min(counts)>1800 and np.array_equal(src[:285],after[:285])
    point=[round(float(data(j)[543:558,700:720].mean()),2)for j in [88,96]]
    assert point[1]>point[0]+15
    return dict(redPixels=counts,stationarySkyRows=285,pointRGBMean=point,checked=116)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(38);p=read(P/'drafts/038-preflight.json')
    assert sha(P/'drafts/038-preflight.json')==pre
    win=root/read(P/'trials/038-input.json')['sourceStudy'];frames=read(win)
    assert sha(win)==cfg['game'] and all(sha(win.parent/k)==v for k,v in frames['sheets'].items())
    survey=read(P/'trials/038-game-survey.json');source=survey['source']
    assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['source']
    assert survey['credit'] in p['notes'] and survey['scale']=='1/30000'
    selection={}
    for event in read(P/'trials/038-framing.json')['sourceSeconds']:
        key=event['shot'];spec=p['gameCandidates'][key]
        first,last=event['rangeSeconds'];series=frames['shots'][key]
        xx,yy,size=series['crop']
        assert spec['rangeSeconds']==[first,last] and series['crop']==event['square']
        pts=series['pts']
        assert len(pts)==event['candidateSourceFrames'] and [pts[0],pts[-1]]==event['candidatePts']
        assert all(y-x==1001 for x,y in zip(pts,pts[1:]))
        selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first,end=last,
           cuts=[dict(window=key,viewport=[xx,yy,size,size],pts=pts)],observation=spec['observation'],
           localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
        '여섯 면이 접힌다. 깃발이 왼쪽으로 180픽셀, 산은 18픽셀 이동할 때 하늘 윗부분은 고정된다. 돌면 옆에 있던 탑이 나온다.',
        '탑이 올라갈 때 같이 따라오던 구름을 떼고 판을 돌린다. 옆에서 보던 선에 두께가 생겨 탑 일부가 가린다.',
        '왼쪽 아래에서 시작한 탐침이 칸을 벗어나기 전 오른쪽 아래 점으로 연결이 바뀐다. 네 곳에서 바깥으로 갈수록 어두워진다.',
        '거리 무늬와 부드러운 바탕을 구분한다. 큰 굴곡에 작은 굴곡이 더해져 구름이 줄어든다. 옆으로 돌리면 다른 굴곡이 보인다.',
        '같은 산을 가린다 해도 빈 경로와 여섯 칸을 지난 두 경로에 남는 양이 다르다. 두 경로의 마지막 값은 각각 67%, 14%다.',
        '관측점과 구름을 고정하고 해의 방향만 돌렸다. 원 안의 같은 영역이 밝아진다.',
        '구름 위로 올라온 탑에 이어 하늘이 어두워지며 별이 드러난다. 같은 산 앞을 이동하는 입체 구름으로 돌아온다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCloud038.Run · 1080×1080 · 60 fps',settings='가로 시야각 90도 · 직교 관측 · 72³ 밀도 재료 · 56단계와 빛 방향 6표본')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(38,p,inventory())==read(P/'trials/038-input.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/038.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(38)
    plate=root/(tested+'.jpg')
    rec=dict(n=38,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot038.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(6,'상자'),(11,'깃발 이동'),(29,'구름 판'),(43,'가까운 점 변경'),(60,'굴곡'),(84,'얇은 경로'),(87,'짙은 경로'),(96,'관측점'),(106,'별'),(114,'봉우리')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='관측소의 일곱 실험')],
       rejected=['cloud038-bab722cede4f3102','cloud038-6855c1083c93ad2b'],
       observation='깃발이 사라진 원근 화면의 깊이를 초기화했다. 구름 위 탑과 37번 산을 추가하고 반복 경계가 보이던 부드러운 무늬의 격자 크기를 맞췄다.',
       remaining='음성 검수, 본 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/038.json',rec);print(h)
if __name__=='__main__':lock()
