import pilot042 as driver
from pilot042 import *
import narrate
import numpy as np

tested='paddle042-b771bf8bf1175218'
pre='d7f731a312ad9339c85984887021aa2dc96c91f16f216c40a090a10edebb3c90'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='3e1173a1c22f5d5eda257676b6dbe48bf2208d80f9708875789ba08a440e413c'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogPaddle042.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot042.py') and sha(P/'score042.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==93 and inspect_capture(folder,cfg,rows)==r['frames']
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
    assert get(11)==[610,255,890,775]
    assert get(22)==[610,255,610,775]
    assert get(53)==[890,255,470,775]
    assert get(59)==[890,255,750,775]
    assert get(62)==[890,255,610,775]
    assert get(73)==[610,255,610,775]
    assert get(84)==[890,255,610,775]
    return dict(samples=len(counts),leastGold=min(counts),wrong=get(11),delayed=get(22),
                restore=get(53),hit=get(59),correct=get(62),present=get(73),partial=get(84))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(42)
    draft=P/'drafts/042-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/042-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/042-replay-screening.json')['source']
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
      '셋째 칸에서 위쪽 판만 올라가고 다섯째에 두 공의 위치가 서로 달라진다.',
      '세 칸을 기다렸다가 양쪽 모두 정확한 입력으로 공을 돌려보낸다. 왼쪽 판도 늦게 움직인다.',
      '왼쪽 판을 먼저 움직인다. 오른쪽 판이 그대로라고 예상해 공이 오른쪽으로 지나간다.',
      '둘째 칸의 상태로 돌아가 셋째에 판을 올리고 넷째에 공이 닿는다. 다섯째에 두 공이 가로 280픽셀 차이로 보인다.',
      '중간 장면을 보여 주지 않으면 공이 판 너머에서 바로 앞쪽으로 옮겨 보인다.',
      '소식이 도착할 때 기다리지 않은 쪽은 다섯째, 두 칸을 기다린 쪽은 셋째에 있다. 다시 계산할 구간은 각각 세 칸과 한 칸이다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogPaddle042.Run · 1080×1080 · sampled teaching poses',settings='직교 카메라 55도 · 단계당 140픽셀 · 오른쪽 판 이동 123픽셀')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(42,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/042.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(42)
    plate=root/(tested+'.jpg')
    rec=dict(n=42,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot042.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(11,'처음 어긋난 모습'),(22,'입력 지연'),(44,'판을 지난 공'),(53,'둘째 칸'),(59,'반사'),(62,'다섯째 칸'),(73,'바로잡은 위치'),(84,'두 칸을 기다린 결과')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='공과 판의 위치 대조')],
       observation='같은 시간에 위와 아래에서 공의 위치와 오른쪽 판 높이를 비교했다. 입력 도착 표시와 시간 눈금은 후반 합성에서 붙인다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/042.json',rec);print(h)
if __name__=='__main__':lock()
