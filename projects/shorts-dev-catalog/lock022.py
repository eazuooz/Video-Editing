"""Pin the corrected pilot, the five selected game windows and the words they can actually show."""
from decisions import *
import pilot022 as pilot
import csv
base=Q/'022'
draft=P/'drafts/022-framing.json'
edits={
 4:('아래에 놓인 돌을 보세요. 다리 하나에 열 개씩 필요해요.','Look at the piles below. Each bridge takes ten stones.'),
 5:('왼쪽은 한 번에 하나씩 옮겨요. 다 지으려면 열 번을 오가야 하죠.','The person on the left carries one at a time. That takes ten trips.'),
 6:('오른쪽 수레 보이세요? 지난번에 일을 마치고 받은 보상이에요.','See the cart on the right? It was a reward for finishing the last job.'),
 7:('둘의 걸음은 똑같아요. 그런데 두 개씩 실은 수레는 다섯 번 만에 끝났죠.','Both walk at the same speed. Carrying two at once, the cart finishes in five trips.'),
 8:('왼쪽은 다섯 개나 남았죠. 다음 일도 줄여 줄 보상이라면 또 해 보고 싶겠죠?','Five are still waiting on the left. Would another time-saving reward tempt you back?'),
 15:('상자는 옆으로 빼고, 돌이 나오는 자리에 가공 장치를 붙여 볼게요.','Move the chest aside and fit the processor right at the outlet.'),
 21:('다른 길이 없다면요? 배를 타고 싶은 사람도 열 번이나 오가야 하죠.','With no other route, even a player who just wants the boat must make ten trips.'),
 31:('두 칸 남았네요. 돌 두 개만 더 옮기면 한 칸이 또 생길 거예요.','Two sections to go. Deliver two more stones and you’ll see the next section appear.')}
observations=[
 '출발 전 양쪽 두 줄에 돌이 다섯 개씩 있다. 오른쪽 손수레가 두 개씩 나른다. 같은 거리와 같은 시간에 왼쪽 다섯 개, 오른쪽 열 개가 도착한다.',
 '벨트 위 금색 받침이 돌을 부각한다. 오른쪽 사람이 벨트를 가리지 않고 표지판에 가서 방향을 바꾸는 동안 다리가 자란다.',
 '상자에 두 개가 남고 이동 중에는 투입이 멎는다. 상자 자리에 가공 장치가 들어서고 새 돌이 곧바로 들어가 오른쪽에 밝은 가공품이 나온다.',
 '차단봉, 배로 이어질 화살표, 열 번의 수고를 표시하고 옆길을 연다. 오른쪽은 돌 다섯 개에 차례로 착지한다. 왼쪽은 다리가 완성되고 나서 건넌다. 같은 부두에서 둘이 만난다.',
 '두 편 모두 돌 여섯 개가 도착한 때 정지한다. 왼쪽은 빈 강, 오른쪽은 세 칸이 보인다. 열 개가 도착하면 두 다리가 모두 완성된다.']
def check_take():
 f=base/'sample-pilot022-83ebe0e130dd2a12.json'
 assert sha(f)=='396fd5f91aa6d7c345914b2cce862c7ffa54d0ab5876f4728e1463fa2eb8abdc'
 w=read(f);cfg=w['inputs'];folder=Path(w['capture'])
 assert cfg==pilot.inputs() and sha(draft)==cfg['plan']
 assert all(sha(pilot.editor/k)==v for k,v in cfg['files'].items())
 assert sha(folder/'trace.csv')==w['trace'] and sha(base/('contact-'+folder.name+'.jpg'))==w['sheet']
 assert len(w['frames'])==363 and all(sha(folder/k)==h for k,h in w['frames'].items())
 with (folder/'trace.csv').open(encoding='utf-8-sig') as fp:
  r=list(csv.DictReader(fp))
 states=[json.loads(q) for q in pilot.score().splitlines()]
 assert len(r)==len(states)==363
 for shot,row in zip(states,r,strict=True):
  assert int(row['frame'])==shot['frame'] and int(row['cue'])==shot['cue'] and abs(float(row['fraction'])-shot['t'])<.0001
  assert abs(float(row['contact']))<.0001
 assert [q['state'][2] for q in states if q['cue']==23 and q['state'][2]>=0]==list(range(7))
 assert len([a for a in r if int(a['cue'])==24])==101
 assert sha(base/'partial-3cd0471ccc011c88.json')=='e72d98e2cff0fd64ba3678f196d0309ea0ad5e0f633cefd51ff265214b87f31c'
 prev=base/'sample-pilot022-d17fcb910a6b7d75.json'
 assert sha(prev)=='5962c4dd182d31b626893f1bb30481fb498ce9944aeb32a58877427ad8e2ebe3'
 assert all(sha(Path(read(prev)['capture'])/k)==h for k,h in read(prev)['frames'].items())
 return f,cfg
def previews():
 names=[(3,0,'양쪽 돌 열 개씩'),(5,25,'한 개와 두 개'),(8,0,'다섯 번 왕복'),(10,20,'자동 운반과 이동'),(15,0,'상자에 돌 두 개'),(16,100,'가공 장치에 직접 연결'),(20,100,'부두까지 한 길'),(23,67,'네 번째 돌 착지'),(24,74,'다리 중앙 보행'),(31,100,'여섯 개를 나른 뒤'),(32,100,'열 개를 나른 뒤')]
 return dict(samples={f'{pilot.keys().index((i,k)):04}.png':caption for i,k,caption in names},
             observation='같은 보행 속도로 짐의 양과 보상 시점만 바꾼다. 가공 장치와 부두의 두 경로는 자체 실험이다.',
             remaining='음성에 맞춘 전체 촬영과 게임 화면 합성, 자막·소리·비교 검수가 남았다.')
def lock():
 import narrate
 f,cfg=check_take()
 t=read(P/'trials/022-framing.json');src=base/t['receipt'];w=read(src)
 assert sha(src)==t['sha256'] and sha(src.with_suffix('.jpg'))==w['photo']==t['photo']
 assert w['scale']=='1/15360' and sha(draft)==t['draftSha']
 g=read(P/'trials/022-game.json');p=read(draft)
 assert sha(P/'trials/022-input.json')==g['input'] and sha(base/'reference-survey.json')==g['reference']
 assert w['config']['header']['script']==p['previousDraft']==g['planSha']
 archive=P/'drafts/022-preflight.json'
 if not archive.exists():
  assert sha(planpath(22))==p['previousDraft']
  with archive.open('xb')as fp:fp.write(planpath(22).read_bytes())
 assert sha(archive)==p['previousDraft']
 p.update(gameShots={},priorPlanSha=sha(draft),status='locked')
 for k,v in p['gameCandidates'].items():
  a=next(z for z in w['items']if z['shot']==v['testShot'])
  start,end=v['rangeMs']
  assert a['rangeMs'][0]<=start<end<=a['rangeMs'][1] and a['square']==v['crop']
  chosen=[q for q in a['pts'] if start*15360<=1000*q<end*15360]
  assert len(set(chosen))==len(chosen)==v['frameCount'] and all(y-x==256 for x,y in zip(chosen,chosen[1:]))
  meta=read(D/'game'/v['sourceId']/'evidence.json')
  assert meta['author']=='FlyMaker Raw Footage' and meta['license']=='Creative Commons Attribution license (reuse allowed)'
  assert meta['sha256']==v['sourceSha']==w['config']['header']['source'] and meta==g['gameCandidate']
  p['gameShots'][k]=dict(clip=v['sourceId'],sha256=v['sourceSha'],start=v['rangeMs'][0]/1000,end=v['rangeMs'][1]/1000,crop=v['crop'],ptsSha=t['sha256'],kind=v['type'],observation=v['observed'][0],localScopeChecked=True,publicApproved=False)
 p['notes'].append('게임 장면은 FlyMaker Raw Footage의 CC 표시 무음 자료에서 고른다. 상자와 가공 장치를 바꾸는 실험에서는 연료 공급을 가정하고 연료가 들어가는 실제 과정은 앞 게임 장면으로 보여 준다. 징검다리는 한 번에 성공한 경로를 보여 주며 실패 뒤 복귀는 설명하지 않는다.')
 p['experiments'][2]['needs']='실제 채굴기에 석탄을 넣는 모습과 모형의 배출구 방향, 대기 중인 돌, 가공 장치를 구분한다.'
 p['experiments'][3]['needs']='각 돌의 윗면에 맞춰 착지한다. 두 길이 한 부두로 이어지고 다리를 걸을 때도 징검다리가 남아 있어야 한다.'
 for i,(ko,en) in edits.items():
  assert p['lines'][i-1]['id']==i
  p['lines'][i-1].update(ko=ko,en=en)
 proof={};cap=dict(path=f.name,sha256=sha(f))
 for item,obs in zip(p['experiments'],observations,strict=True):
  item.update(pilot=obs,engineVersion=cfg['environment']['version'],recording='CatalogQuarry022.Display · 1080×1080 · 60 fps',settings='Walk_A/B/C · Idle_A · Jump_B_Full · 60 poses')
  proof[item['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 check(22,p,inventory())
 assert sha(planpath(22))==p['previousDraft'] or read(planpath(22))==p
 store(planpath(22),p)
 store(base/'pilot.json',dict(planSha=sha(planpath(22)),originalPilotPlan=sha(draft),experiments=proof))
 _,actual=narrate.locked(22)
 store(P/'trials/022.json',dict(n=22,plan=sha(draft),lockedPlan=actual,pilotSha=sha(base/'pilot.json'),config=cfg,proof=f.name,sha256=sha(f),driver=sha(P/'pilot022.py'),observations=observations,
  priorAttempts=['3cd0471ccc011c88','d17fcb910a6b7d75'],visualCheck='처음에는 다리 중앙의 틈에 걸려 24번 74%에서 중단됐다. 보행 면을 연결하고 짐을 옆에서 보이게 했다. 두 번째의 311장 중 135개 기본 표본을 보고 수송 중인 돌과 출발·정지 시점, 닫힌 길을 보완했다. 세 번째 363장 전체의 기록과 해시를 확인했다. 27개 대사의 0·25·50·75·100%와 확대 표본 15개를 살폈다.',extraViews=[[5,25],[8,0],[10,20],[10,70],[11,35],[15,50],[20,100],[21,100],[23,17],[23,33],[23,67],[23,83],[24,74],[31,100],[32,100]],localOnly=True,realTimePlayback=False,humanApproved=False,final=False,**previews()))
 print(actual)
if __name__=='__main__':lock()
