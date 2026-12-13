import pilot043 as driver
from pilot043 import *
import narrate
import numpy as np

tested='ocean043-7b091aaf1a041daa'
pre='d1265f1215c4ed5e2e511452b8c98067d74874c22e8b297521f5a8363b1d0157'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='605cda0f95453246db7e75940cc3c2d4d872b72e875c38f74052fa6410a62a36'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogOcean043.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot043.py') and sha(P/'score043.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==109 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    counts=[]
    for j,row in enumerate(rows):
        with Image.open(W/tested/f'{j:05}.png')as im:rgb=np.asarray(im).astype(int)
        a,b=[round(float(row[k])) for k in ('ax','ay')]
        r,g,v=rgb[b-18:b+18,a-18:a+18].transpose(2,0,1)
        counts.append(int(((r>165)&(g>108)&(v<104)).sum()))
    assert min(counts[:62])>85
    assert [i for i,n in enumerate(counts) if n<85]==[67,68]
    get=lambda j:[float(rows[j][k]) for k in ('ax','ay','bx','by')]
    assert get(29)[1]<get(25)[1]<get(33)[1]
    assert get(44)[1]==get(53)[1] and get(44)[2]>get(53)[2]
    assert get(67)==get(68) and get(83)==get(84)
    return dict(samples=len(counts),leastGoldSide=min(counts[:62]),occludedInWideView=[67,68],
        added=get(29),subtracted=get(33),roundCrest=get(44),sharpCrest=get(53))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(43)
    draft=P/'drafts/043-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/043-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/043-ocean-screening.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][k]
        assert sha(root/coords['review'])==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/15360 and z*15360-pts[-1]==256 and len(pts)==len(coords['pixels'])==180
        assert pts==list(range(a*15360,z*15360,256))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=k,viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
      '등대를 기준으로 부표가 한 차례 들썩인 뒤 높이와 횟수가 커진다.',
      '큰 물결 최고점에서 작은 물결을 더한 결과와 뺀 결과가 부표 높이로 구별된다. 이후 뒤로 넓어진다.',
      '무늬가 사라지는 측면에서 노란 점 옆 흰 점들이 봉우리로 모인다. 가장자리 여백은 합성 때 가린다.',
      '노란 점이 오른쪽, 아래, 왼쪽을 거쳐 돌아온다. 두 물결이 만나는 낮은 시점에서 앞마루가 잠시 노란 점을 가린다. 이때 점 대신 봉우리 전체를 안내한다. 정지 후 위에서 열이 보인다.',
      '얕은 물은 밝게 표시했다. 같은 상공에서 규칙적인 줄이 비껴 교차한다.',
      '사선으로 돌아온 뒤 마루의 흰 거품과 경사면에 비치는 빛을 차례로 확인했다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogOcean043.Run · 1080×1080 · sampled teaching poses',settings='직교 시점 7~90도 · 측면 폭 13.6칸 · 전경 폭 16.8칸')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(43,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/043.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(43)
    plate=root/(tested+'.jpg')
    rec=dict(n=43,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot043.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(8,'부표'),(29,'합'),(33,'차'),(44,'둥근 마루'),(53,'좁은 마루'),(68,'측면'),(72,'위'),(88,'엇갈림'),(108,'빛')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='부표와 마루의 변화')],
       observation='수면의 두 점을 좌표와 대조하고 표식이 필요한 측면 구간에서 노란색이 보이는지 확인했다. 최종 합성에서 가장자리와 눈금, 변위 안내를 확인한다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/043.json',rec);print(h)
if __name__=='__main__':lock()
