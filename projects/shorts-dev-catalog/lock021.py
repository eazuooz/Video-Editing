"""Pin the corrected pilot, the four selected game windows and the words they can actually show."""
from decisions import *
import pilot021 as pilot
import csv
base=Q/'021'
draft=P/'drafts/021-framing.json'
edits={
 5:('두 화면에서 보낸 결과를 그대로 믿으면, 열쇠 하나가 둘로 늘어납니다.','Trust both reports and one key turns into two.'),
 7:('이번엔 열쇠를 집어도 될지 서버에 물어볼게요.','This time, ask the server for the key.'),
 11:('위쪽을 보세요. 오른쪽을 눌러도 답이 와야 움직여요.','Watch the top lane. Press right and wait for the reply before moving.'),
 13:('그런데 서버에선 이미 문이 잠겼어요. 그 소식이 늦게 도착했죠.','But on the server, the gate was already locked. The news arrived late.'),
 21:('이백 명의 위치 대신, 이 조를 부두로 보내자는 명령을 나눠 볼게요.','Instead of two hundred positions, share the order to send the group to the pier.'),
 23:('똑같은 곳에서 같은 규칙으로 출발하면, 따로 계산해도 길이 같죠.','Start in the same place with the same rules, and both simulations follow the same route.'),
 25:('왼쪽은 두 상자, 오른쪽은 한 상자예요. 벌써 보상이 다르죠.','Two packages on the left, one on the right. The rewards already differ.'),
 26:('양쪽에 같은 숫자표를 줄게요. 일곱 이상이면 두 상자를 받습니다.','Give both sides identical number lists. Seven or more earns two packages.'),
 27:('두 번째 숫자는 팔이에요. 양쪽 다 두 상자죠.','The second draw is eight. Both sides get two packages.'),
 28:('그런데 오른쪽이 새소리를 고르느라 팔을 먼저 써 버리면요?','What if the right side spends that eight on a bird call?'),
 29:('오른쪽은 숫자 일이 나와 한 상자만 받아요. 되감아서 소리용 표를 따로 주면, 둘 다 팔을 뽑죠.','The right draws one and gets one package. Rewind and give sound its own list. Now both draw eight.'),
 32:('같은 차례에 같은 명령을 실행해 발을 맞추는 방식, 록스텝이라고 해요.','Keeping in step by executing the same commands on the same turn is called lockstep.'),
 34:('한 사람을 움직일 땐 빠른 반응이, 수백 명을 움직일 땐 적은 통신량이 중요했어요.','In these examples, one character needs quick feedback, while hundreds call for less traffic.')}
observations=[
 '두 사람이 서로 마주 보며 열쇠에 다가온다. 같은 열쇠 두 개를 주장한 화면에서 요청 두 개로 전환한 뒤 왼쪽만 받는다. 6번의 거짓 보고 예시와 9번의 빈자리 거절을 구분한다.',
 '윗줄은 답이 와야 출발한다. 아랫줄은 먼저 열린 문을 통과한다. 확인 위치로 옮겨 문 앞에서 위쪽 입력만 다시 적용한다. 보라색은 예측한 도착점이고 녹색은 정정 뒤 경로다.',
 '같은 부두마다 200명이 움직인다. 23번에서 두 조의 위치와 이동이 일치한다. 통신 실측과 모형의 걷기 간격을 구분하고 두 화면의 차례를 편집 때 함께 적는다.',
 '상자를 열어도 두 인물의 얼굴이 보인다. 양쪽에 8이 뜨고, 오른쪽이 새소리에 먼저 쓰면 8과 1로 갈린다. 두 번째 상자 전으로 되감아 소리에 별도 수열을 쓴 결과는 8과 8이다.',
 '두 줄 모두 두 번째 차례에 정지 표식이 보인다. 차례가 늦어진 뒤 두 인물이 함께 다시 움직인다. 발에 가린 숫자는 제거했다. 공통 시계는 편집 때 두 줄 바깥에 한 번만 쓴다.']
def check_take():
 f=base/'sample-pilot021-b5de5b60d23ed8b2.json'
 assert sha(f)=='8f5d6cbb23cf10ffbd654f5e4d463bf84f355901b23f88bf7e599b645d28e9f5'
 w=read(f);cfg=w['inputs'];folder=Path(w['capture'])
 assert cfg==pilot.inputs() and sha(draft)==cfg['plan']
 assert all(sha(pilot.editor/k)==v for k,v in cfg['files'].items())
 assert sha(folder/'trace.csv')==w['trace'] and sha(base/('contact-'+folder.name+'.jpg'))==w['sheet']
 assert len(w['frames'])==140 and all(sha(folder/k)==h for k,h in w['frames'].items())
 with (folder/'trace.csv').open(encoding='utf-8-sig') as fp:
  r=list(csv.DictReader(fp))
 assert len(r)==140 and all(abs(float(a['contact']))<.0001 for a in r)
 assert len([a for a in r if int(a['guests'])==400])==20
 old=base/'sample-pilot021-222046946757aae0.json'
 assert sha(old)=='051431b455b4ed530c1f2f19a7682490c58aaa1b98c3498589e5cabde1a48984'
 a=read(old)
 assert [i for i,(k,v)in enumerate(w['frames'].items())if a['frames'][k]!=v]==list(range(95,140))
 return f,cfg
def lock():
 import narrate
 f,cfg=check_take()
 t=read(P/'trials/021-framing.json');src=base/t['receipt'];w=read(src)
 assert sha(src)==t['sha256'] and sha(src.with_suffix('.jpg'))==w['photo']==t['photo']
 assert w['scale']=='1/15360' and sha(draft)==t['draftSha']
 g=read(P/'trials/021-game.json');p=read(draft)
 assert sha(P/'trials/021-input.json')==g['input'] and sha(base/'reference-survey.json')==g['reference']
 assert w['header']['plan']==p['previousDraft']==g['planSha']
 archive=P/'drafts/021-preflight.json'
 if not archive.exists():
  assert sha(planpath(21))==p['previousDraft']
  with archive.open('xb')as fp:fp.write(planpath(21).read_bytes())
 assert sha(archive)==p['previousDraft']
 p.update(gameShots={},priorPlanSha=sha(draft),status='locked')
 for k,v in p['gameCandidates'].items():
  a=next(z for z in w['items']if z['shot']==v['testShot'])
  # Only use the first eight seconds of the 10 s G2 survey, before scouting starts.
  if k=='G2':
   assert a['rangeMs']==[218000,228000] and v['rangeMs']==[218000,226000]
   a=dict(a,rangeMs=v['rangeMs'],pts=[q for q in a['pts'] if 218*15360<=q<226*15360])
  assert a['rangeMs']==v['rangeMs'] and a['square']==v['crop']
  assert len(set(a['pts']))==len(a['pts'])==v['frameCount'] and all(y-x==256 for x,y in zip(a['pts'],a['pts'][1:]))
  meta=read(D/'game'/v['sourceId']/'evidence.json')
  assert meta['author']=='NickSturzz' and meta['license']=='Creative Commons Attribution license (reuse allowed)'
  assert meta['sha256']==v['sourceSha']==w['header']['video'] and meta==g['gameCandidate']
  p['gameShots'][k]=dict(clip=v['sourceId'],sha256=v['sourceSha'],start=a['rangeMs'][0]/1000,end=a['rangeMs'][1]/1000,crop=v['crop'],ptsSha=t['sha256'],kind=v['type'],observation=v['observed'][0],localScopeChecked=True,publicApproved=False)
 p['notes'][2]='결정판 일꾼 화면은 NickSturzz의 CC 표시 무음본에서 골랐다. 로컬 검수용이다. 29번은 두 번째 보상 직전으로 되돌려 비교한다. 실행 차례의 숫자는 촬영 프레임과 구분한다.'
 for i,(ko,en) in edits.items():
  assert p['lines'][i-1]['id']==i
  p['lines'][i-1].update(ko=ko,en=en)
 proof={};cap=dict(path=f.name,sha256=sha(f))
 for item,obs in zip(p['experiments'],observations,strict=True):
  item.update(pilot=obs,engineVersion=cfg['environment']['version'],recording='CatalogCourier021.Display · 1080×1080 · 60 fps',settings='Walk_A/B/C · Idle_A · 60 poses')
  proof[item['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 check(21,p,inventory())
 assert sha(planpath(21))==p['previousDraft'] or read(planpath(21))==p
 store(planpath(21),p)
 store(base/'pilot.json',dict(planSha=sha(planpath(21)),originalPilotPlan=sha(draft),experiments=proof))
 _,actual=narrate.locked(21)
 store(P/'trials/021.json',dict(n=21,plan=sha(draft),lockedPlan=actual,pilotSha=sha(base/'pilot.json'),config=cfg,proof=f.name,sha256=sha(f),driver=sha(P/'pilot021.py'),observations=observations,
  priorAttempts=['8f4f52251fef5113','222046946757aae0'],visualCheck='처음에는 발걸음에 비해 인물의 몸이 옆으로 틀어졌고 열린 뚜껑이 얼굴을 가렸다. 두 번째에는 방향을 바로잡았지만 뚜껑과 숫자가 일부 가렸다. 세 번째에는 상자와 인물을 옮기고, 발아래 차례 표시를 없앴다. 140개 표본 중 앞 95장의 해시는 두 번째와 같다. 변경된 45장은 따로 대조했다.',localOnly=True,final=False))
 print(actual)
if __name__=='__main__':lock()
