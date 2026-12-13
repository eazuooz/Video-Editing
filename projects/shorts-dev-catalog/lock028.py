"""Bind the tested order of decisions to an independent example, then lock the read."""
import pilot028 as driver,score028,narrate
from decisions import *
root=Q/'028'
pre='7e4a875565107bd4af49461debed3f3f96ee2d058a4ad02344d257fc11f8a2a4'
tested='trail028-aedab89590f96b2f'
observations=[
 '같은 출발점과 등대 사이에 바위산을 세우고 길을 꺾는다. 직선과 두 변의 합을 비교하고 달려 온 길을 민트색으로 채운다.',
 '같은 7초 지점에서 아래쪽 산만 넓힌다. 위는 등대까지 이어지고 아래는 산 앞에서 빨간 선이 끊긴다. 접하는 순간에도 불이 빨갛다.',
 '흰 깃발 둘 사이의 노란 깃발만 출발점으로 당긴다. 같은 길에서 앞 간격이 줄고 뒤가 길어진다.',
 '빈터에서 자리를 옮기는 인물과 굽은 강을 따라 배열한 세 건물을 따로 보여 준다. 두 도시의 실제 지도를 재현한 장면으로 제시하지 않는다.']
def once(path,obj):
 if not path.exists():store(path,obj)
 assert read(path)==obj
 return dict(path=path.name,sha256=sha(path))

def trial():
 f=root/(tested+'.json');r=read(f);cfg=r['inputs']
 assert sha(f)=='47b5422c9ecb69bad4276a5755167165df9a7df83dc0ff4c44d6b1de0cd4facc'
 assert cfg['plan']==pre and cfg['source']==sha(driver.editor/driver.file)==sha(P/'CatalogTrail028.cs.txt')
 assert cfg['driver']==sha(P/'pilot028.py') and sha(P/'score028.py')==r['scoreSource']
 assert sha(f.with_suffix('.jpg'))==r['sheet']
 assert sha(W/'trail028-2ace3e80c82fef96/trace.csv')=='c376646b0cc5405a78bd593c46a22da0f6545c1fd9e9fda104751e3b870d2860'
 rows=score028.samples()
 folder=W/tested
 assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
 assert len(rows)==93 and driver.inspect_capture(folder,cfg,rows)==r['frames']
 assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
 assert all(sha(R/name)==value for name,value in cfg['assets'].items())
 return dict(path=f.name,sha256=sha(f)),cfg
def lock():
 cap,cfg=trial()
 plan=planpath(28);assert sha(plan)==pre
 p=read(plan);assert sha(P/'drafts/028-framing.json')==pre
 game=read(P/'trials/028-game.json');assert game['planSha']==sha(P/'drafts/028-trail.json')
 win=root/'windows-4a9ba0fa6a458b69.json'
 evt=root/'trail-events-v1.json';checked=read(evt)
 assert sha(evt)=='b5c2496b176b945afa2bf902dc471cad694e0e33e61f73c1fd2e16e413ce4ab0' and checked['source']==sha(P/'events028.py')
 assert sha(win)==game['passes'][0]['sha256']==checked['cuts']
 assert sha(win.with_suffix('.jpg'))==read(win)['photo']
 p.update(status='locked',priorPlanSha=pre,gameShots={})
 details=['기수가 그늘진 숲에서 밝은 길로 나온다.','나무 사이 시야가 열리고 큰 바위가 보인다. 앞의 암전은 제외한다.','앞선 시각의 다른 구간으로 돌아가 말이 지나가는 굽이와 나무를 본다.']
 for block,obs in zip(checked['samples'],details,strict=True):
  k=block['shot'];c=game['candidates'][k]
  assert len([r for r in block['frames']if c['firstPts']<=r[0]<=c['lastPts']])==c['availableSourceFrames']
  p['gameShots'][k]=dict(clip=p['clip'],start=c['rangeMs'][0]/1000,end=c['rangeMs'][1]/1000,crop=c['square'],observation=obs,sha256=game['clip']['sha256'],localScopeChecked=True,ptsSha=sha(win),eventSha=sha(evt))
 p['notes'][2]='Ftug의 무음 숲길 영상에서 암전을 제외했다. 세 구간을 분리해 사용한다. 등대, 깃발, 도시는 관찰을 풀어 본 별도 모형이다.'
 proof={}
 for s,obs in zip(p['experiments'],observations,strict=True):
  s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogTrail028.Run · 1080×1080 · 60 fps',settings='5 m/s · 거리와 경로 · 시선과 반지름 · 표지 간격 · 도시 축약')
  proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 assert check(28,p,inventory())==read(P/'trials/028-input.json')['checks']
 assert not (root/'pilot.json').exists() and not (P/'trials/028.json').exists()
 store(plan,p)
 pilot=once(root/'pilot.json',dict(planSha=sha(plan),originalPilotPlan=pre,experiments=proof))
 _,h=narrate.locked(28)
 plate=root/(tested+'.jpg')
 rec=dict(n=28,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(evt),
  runner=sha(P/'pilot028.py'),observations=observations,
  samples={'00001.png':'출발','00005.png':'직선','00012.png':'굽이','00019.png':'도착','00030.png':'가려짐','00032.png':'열림','00036.png':'접선','00038.png':'넓은 산','00060.png':'깃발','00069.png':'두 번째 표지','00082.png':'빈터','00092.png':'도시 간격'},
  extra=[dict(path=plate.name,sha256=sha(plate),title='접선 판정 수정 후 93장'),dict(path=win.with_suffix('.jpg').name,sha256=read(win)['photo'],title='숲길과 바위 · 원본 탐색 범위')],
  rejected=dict(key='trail028-2ace3e80c82fef96',trace=sha(W/'trail028-2ace3e80c82fef96/trace.csv'),frame=36,pixelWas=[68,210,180]),
  observation='첫 시험에서 접점의 간격이 0인데 아래 등대가 민트색이었다. 방향 벡터를 반올림하기 전 거리 식을 배정밀도로 계산하고 닿으면 가려지는지 픽셀과 수치로 다시 확인했다.',
  remaining='대사에 맞춘 본편 촬영과 음성 검수가 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
 once(P/'trials/028.json',rec);print(h)
if __name__=='__main__':lock()
