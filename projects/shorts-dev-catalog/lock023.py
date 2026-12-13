from decisions import *
import pilot023 as pilot
from trail023 import PILOT
base=Q/'023'
draft=P/'drafts/023-framing.json'
edits={
 3:('두 차 중 어느 차가 먼저 문을 지날까요?', 'Which car will reach the gate first?'),
 6:('문 하나에서 다음 문까지, 둘 다 딱 반 초가 걸려요.', 'Both take exactly half a second from one gate to the next.'),
 9:('저 멀리 있는 문은 가까워져도 조금씩만 커져요.', 'A distant gate grows only a little as we approach.'),
 10:('그런데 아래는 시야가 넓어서, 바로 옆 기둥까지 들어와요.', 'The wider view below also catches the posts right beside us.'),
 11:('가까운 기둥은 순식간에 화면 밖으로 밀려나죠. 그래서 더 빨라 보여요.', 'Near posts sweep out of view in an instant. That can make the ride feel faster.'),
 12:('다시 게임에서, 옆의 벽과 멀리 있는 길을 보세요.', 'Back in the game, watch the wall beside us and the road in the distance.'),
 13:('가까운 벽이 훨씬 빨리 스치죠?', 'See how quickly the nearby wall sweeps by?'),
 14:('부스터를 쓴 느낌도, 속도를 올리지 않고 낼 수 있을까요?', 'Can we suggest a boost without making the car any faster?'),
 16:('차가 갑자기 작아지니까 앞으로 튀어나간 것 같죠?', 'The car suddenly looks smaller. Did it seem to surge ahead?'),
 20:('아래는 카메라가 조금 늦게 출발했다가 다시 따라잡아요.', 'Below, the camera sets off a little later and then catches up.'),
 24:('시연에서도 길가에 줄을 그었어요. 일 초에 열다섯 장씩 찍어 볼게요.', 'We painted stripes on our test track too. Let’s capture fifteen pictures a second.'),
 28:('사진 사이에 비어 있던 길이 이어져 보여서, 덜 끊겨 보일 수 있죠.', 'The streak helps bridge the gaps between pictures, so the jumps can look softer.'),
 29:('이번엔 차가 있던 자리 세 곳에 윤곽을 남겨 볼게요. 이렇게 잔상이 따라오죠.', 'This time we leave three earlier images of the car behind. See the trail?'),
 30:('그럼 같은 문을 지나는 순간을, 두 곳에서 찍어 볼까요?', 'What if we film the same gate crossing from two places?'),
 33:('카메라가 따라가지 않으니까 차가 이동한 거리가 그대로 드러나죠.', 'When the camera stays still, you can see how far the car moves.'),
 35:('숫자를 안 봐도, 가까운 길가가 스치는 것만으로 속도가 느껴지죠?', 'Even without the numbers, the rush of the nearby road gives us a sense of speed.')
}
observations=[
 '38도와 75도에서 차 중심은 같은 순간 같은 문을 지난다. 6m 앞 기둥은 넓은 시야에서만 화면 안에 든다.',
 '같은 초속 20m에서 카메라가 6m에서 10m로 물러나면 차가 작아진다. 측면에서는 카메라와 차의 간격이 늘어난다.',
 '출발 후 12프레임 늦게 움직인 카메라가 다시 따라잡는다. 간격을 회복한 뒤에만 아래 화면을 넓힌다.',
 '24번째 시점에서 노출 중 가까운 연석과 기둥이 번지고 차 중앙은 또렷하다. 잔상은 측면에서 이전 세 위치가 분리된다.',
 '노란 선 위를 지나는 30번째 시점에 차와 기둥이 나란하다. 60번째에 측면에서 사라지고 추적 화면에 남는다.'
]
def check_take():
 assert sha(P/'trials/023-lens-observation.json')=='7b1dcba1860a30595e584d4af42e742b480af0310f8ba79df56c6424c2b868f0'
 proof=read(P/'trials/023-lens-observation.json');v=read(PILOT)
 assert proof['sha256']==sha(PILOT) and proof['runner']==sha(P/'pilot023.py')
 assert v['inputs']==pilot.inputs() and sha(draft)==v['inputs']['plan']==proof['plan']
 folder=Path(v['capture'])
 assert all(sha(pilot.editor/k)==h for k,h in v['inputs']['files'].items())
 assert sha(folder/'trace.csv')==v['trace'] and sha(PILOT.with_suffix('.jpg'))==v['sheetSha']
 assert len(v['frames'])==191 and all(sha(folder/k)==h for k,h in v['frames'].items())
 assert all(sha(base/e['path'])==e['sha256'] for e in proof['extra'])
 assert sha(base/proof['trail']['proof'])==proof['trail']['sha256'] and sha(P/'trail023.py')==proof['trail']['source']
 assert len(v['exposure'])==15 and v['exposure'][6]['near']>100*v['exposure'][6]['body']
 return PILOT,v['inputs']
def lock():
 import narrate
 f,cfg=check_take()
 t=read(P/'trials/023-framing.json');src=base/t['receipt'];w=read(src)
 assert sha(src)==t['sha256'] and sha(src.with_suffix('.jpg'))==w['photo']==t['photo']
 assert w['scale']=='1/1000' and sha(draft)==t['draftSha']
 g=read(P/'trials/023-game.json');p=read(draft)
 assert sha(P/'trials/023-input.json')==g['input'] and sha(base/'reference-survey.json')==g['reference']
 assert w['config']['header']['script']==p['previousDraft']==g['planSha']
 archive=P/'drafts/023-preflight.json'
 if not archive.exists():
  assert sha(planpath(23))==p['previousDraft']
  with archive.open('xb')as fp:fp.write(planpath(23).read_bytes())
 assert sha(archive)==p['previousDraft']
 p.update(gameShots={},priorPlanSha=sha(draft),status='locked')
 for k,v in p['gameCandidates'].items():
  a=next(z for z in w['items']if z['shot']==v['testShot'])
  start,end=v['rangeMs']
  assert a['rangeMs'][0]<=start<end<=a['rangeMs'][1] and a['square']==v['crop']
  chosen=[q for q in a['pts'] if start<=q<end]
  assert len(set(chosen))==len(chosen)==v['frameCount'] and all(y-x in (16,17) for x,y in zip(chosen,chosen[1:]))
  meta=read(D/'game'/v['sourceId']/'evidence.json')
  assert meta['author']=='GranaDy' and meta['license']=='Creative Commons Attribution license (reuse allowed)'
  assert meta['sha256']==v['sourceSha']==w['config']['header']['source'] and meta==g['gameCandidate']
  p['gameShots'][k]=dict(clip=v['sourceId'],sha256=v['sourceSha'],start=v['rangeMs'][0]/1000,end=v['rangeMs'][1]/1000,crop=v['crop'],ptsSha=t['sha256'],kind=v['type'],observation=v['observed'][0],localScopeChecked=True,publicApproved=False)
 p['notes'].append('GranaDy의 CC 표시 독립 영상을 무음으로 발췌한다. 등속, 가속, 지연과 노출 시간은 별도 Unity 실험에 한정한다.')
 for i,(ko,en) in edits.items():
  assert p['lines'][i-1]['id']==i
  p['lines'][i-1].update(ko=ko,en=en)
 proof={};cap=dict(path=f.name,sha256=sha(f))
 for item,obs in zip(p['experiments'],observations,strict=True):
  item.update(pilot=obs,engineVersion=cfg['environment']['version'],recording='CatalogLens023.Display · 1080×1080 · 60 fps',settings='Car_1_MC_A · 10m gates · square sensor')
  proof[item['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 check(23,p,inventory())
 assert sha(planpath(23))==p['previousDraft'] or read(planpath(23))==p
 store(planpath(23),p)
 store(base/'pilot.json',dict(planSha=sha(planpath(23)),originalPilotPlan=sha(draft),experiments=proof))
 _,actual=narrate.locked(23)
 r=read(P/'trials/023-lens-observation.json')
 r.update(lockedPlan=actual,pilotSha=sha(base/'pilot.json'),config=cfg,observations=observations,locked=True,localOnly=True,realTimePlayback=False,humanApproved=False,remaining='본편 촬영과 편집, 자막·소리와 원본 대조가 남았다.')
 store(P/'trials/023.json',r)
 print(actual)
if __name__=='__main__':lock()
