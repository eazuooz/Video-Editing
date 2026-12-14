import pilot047 as driver
from pilot047 import *
import narrate
import numpy as np

tested='walk047-9f0556b75754c799'
pre='4cb20b6cfb815701f598a9ec8b84a0ff86d4bed06505b1eda0566d481a0415fa'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='69d2889163509b63757e3259d2f0d9400c8a3ae853d73a3ff953d0bf996bed53'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogWalk047.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot047.py') and sha(P/'score047.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==137 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    poses=pilot_rows()
    folder=W/tested
    rows=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    body=(folder/'geometry.txt').read_text().split()
    assert 'Walk_A' in body and body[-4]=='vertices'
    assert len(rows)==len(poses)==137
    heights=[]
    for s,z in zip(poses,rows,strict=True):
        for j,a in enumerate(s['actors']):
            assert abs(float(z[f'foot{j}'])-3.5)<.01
            heights.append(float(z[f'height{j}']))
    samples=[float(r['joint0'])for r in rows if int(r['id'])==15]
    assert len(set(samples))>=3
    assert poses[42]['checked']==68 and poses[70]['checked']==31
    assert poses[42]['segments']==poses[70]['segments']
    assert poses[90]['checked']==60 and poses[90]['steps']==15
    assert len(poses[103]['actors'])==2 and len(poses[122]['actors'])==3
    assert len(poses[119]['segments'])==len(score047.ARROWS)
    before=root/'walk047-7e423176f3d4216e.json'
    assert sha(before)=='ef285cd357ebdb967896d5bda6eef816fee4de396a502a9db2be210d4efcc92e'
    assert read(before)['inputs']['score']==read(root/(tested+'.json'))['inputs']['score']
    return dict(earlierCapture=sha(before),samples=len(poses),markers=len(rows),mappedFeet=len(heights),
      heightRange=[min(heights),max(heights)],vertices=int(body[-5]),walkingSample=samples,
      rigNote='캐릭터 3의 정점 수를 가정하던 초기 검사를 캐릭터 1의 고정 파일과 실제 임포트 메시, UV, 삼각형 및 보행 클립 대조로 수정했다.',
      initialAttempt=sha(root/'walk047-fbbc13c4ab07ee3b-attempt.json'))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(47)
    draft=P/'drafts/047-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/047-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/047-route-survey.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][v['survey']]
        assert sha(win.parent/coords['review'])==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/15360 and z==(pts[-1]+256)/15360
        assert len(pts)==len(set(coords['pixels']))==v['frames']
        assert all(y-x==256 for x,y in zip(pts,pts[1:]))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=v['survey'],viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['빈 바닥의 아홉 칸이 벽에 막힌다. 통과 가능한 이웃만 초록 선으로 이어진다.', '파란 영역이 벽을 돌아 문까지 번진다. 문에서부터 이어 온 길을 따라 열세 걸음 이동한다.', '벽을 치운 예상 거리의 칸 수는 오른쪽 여덟 칸, 왼쪽 열 칸으로 달라진다. 벽을 되돌리고 초록 영역을 확인한다.', '같은 노란 길을 유지하면서 파란 칸 68개와 청록 칸 31개를 같은 위치에서 교대로 보여 준다.', '위쪽에 빨간 벽이 하나 더 생긴다. 아래로 열다섯 걸음 이동한 뒤 통로 한 줄과 비교한다.', '문을 열고 한 걸음 뒤의 갈림길에서 노란 인물과 보랏빛 인물이 나뉜다. 걸음 간격이 같아도 윗길은 두 걸음 먼저 도착한다.', '거리 표시가 문에서 시작한다. 방향을 따라 서로 다른 세 지점에서 같은 문으로 향한다. 앞쪽 벽에 가리던 발은 벽 높이를 낮춰 확인했다.', '첫 지도에서 나온 길을 거슬러 확인한다. 세 출발점은 같은 화살표를 사용한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogWalk047.Run · 1080×1080 · sampled teaching poses',settings='직교 카메라 · 내려다보는 각도 55도 · 한 칸 폭 80 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(47,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/047.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(47)
    plate=root/(tested+'.jpg')
    rec=dict(n=47,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot047.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(8,'막힌 길'),(15,'그래프'),(42,'다익스트라'),(65,'에이스타'),(70,'같은 길'),(77,'윗길'),(94,'하나의 통로'),(103,'재탐색'),(122,'세 출발점'),(133,'경로 복원')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='이동과 시야 검수')],
       observation='여덟 실험에서 137장과 보행 위치를 대조했다. 색을 칠한 칸 수와 인물이 움직인 거리를 따로 표시한다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/047.json',rec);print(h)
if __name__=='__main__':lock()
