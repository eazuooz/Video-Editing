"""Bind the tested order of decisions to an independent example, then lock the read."""
import pilot026 as driver,score026,narrate
from decisions import *
root=Q/'026'
pre='edb996a22061bb88ed5c1512e03b4c6cbff6fd958475782036eeaf7f792eebf2'
tested='choice026-67bf4630ed464f31'
observations=[
 '먼저 5 두 장과 3 두 장이 올라간다. 4가 앞면에서 멎은 뒤 오른쪽 문이 열리고, 그다음 열쇠가 움직인다.',
 '이번에는 왼쪽에 열쇠가 먼저 꽂힌다. 똑같이 4가 나와 오른쪽 문이 열려도 열쇠는 왼쪽에 남는다.',
 '결정 전에 왼쪽을 고정하면 홀수 세 곳만 맞는다. 눈을 알고 고를 때는 여섯 곳 모두 맞힐 수 있다.',
 '10과 4를 지우면 6장이 남는다. 5와 노란색 2가 들어온다. 제출할 5장만 모으고 9 한 쌍과 5는 남긴다.',
 '왼쪽 동전은 한 칸을 간다. 오른쪽에서는 홀수로 두 칸 간 모습과 짝수로 제자리에 남은 모습을 따로 보여 준다.'
]
def once(path,obj):
 if not path.exists():store(path,obj)
 assert read(path)==obj
 return dict(path=path.name,sha256=sha(path))

def trial():
 f=root/(tested+'.json');r=read(f);cfg=r['inputs']
 assert sha(f)=='242365c7495ef5e1a50b8f9a499e8f555ff69520ddd15eff355946ed549fb375'
 assert cfg['plan']==pre and cfg['source']==sha(driver.editor/driver.file)==sha(P/'CatalogChoice026.cs.txt')
 assert cfg['driver']==sha(P/'pilot026.py') and sha(P/'score026.py')==r['scoreSource']
 assert sha(f.with_suffix('.jpg'))==r['sheet']
 assert sha(root/'choice026-ec8c7acd19eb25f4.json')=='3299bd33c254a6af7a963a9a71610dcbc4bea9b3b5eab67c35763509f222a19e'
 rows=score026.samples()
 folder=W/tested
 assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
 assert len(rows)==49 and driver.inspect_capture(folder,cfg,rows)==r['frames']
 assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
 assert all(sha(R/name)==value for name,value in cfg['assets'].items())
 return dict(path=f.name,sha256=sha(f)),cfg
def lock():
 cap,cfg=trial()
 plan=planpath(26);assert sha(plan)==pre
 p=read(plan);once(P/'drafts/026-preflight.json',p)
 game=read(P/'trials/026-game.json');assert game['planSha']==pre
 win=root/'windows-36612c8e432adbfd.json'
 evt=root/'hand-events-v1.json';checked=read(evt)
 assert sha(evt)=='1bb9db85d7ebb126b61d091296527d4f49cc89cabc59cf707ea7a50ef0a47c9e' and checked['source']==sha(P/'events026.py')
 assert sha(win)==game['windows']==checked['cuts']
 assert sha(win.with_suffix('.jpg'))==read(win)['photo']
 p.update(status='locked',priorPlanSha=pre,gameShots={})
 for scene,block in zip(read(win)['items'],checked['samples'],strict=True):
  k=scene['shot'];c=p['gameCandidates'][k]
  assert block['shot']==k and scene['pts']==[a[0] for a in block['frames']]
  assert scene['rangeMs']==[round(1000*c[t])for t in ('start','end')] and c['crop']==scene['square']
  assert c['sha256']==game['gameCandidate']['sha256']
  p['gameShots'][k]=dict(c,ptsSha=sha(win),eventSha=sha(evt))
 p['notes'][-1]='OnlyGameplay의 세 구간에서 확인한 손패와 개봉 장면만 무음으로 사용한다. 선택 버튼이 보여도 구매자의 최종 획득은 단정하지 않는다.'
 p['experiments'][0].update(needs='흰 앞면의 눈을 기준으로 한다. 눈이 멎은 뒤 열쇠가 움직인다. 왼쪽은 홀수, 오른쪽은 짝수다.',result='짝수 문 뒤에 놓인 상자와 열쇠가 맞는다.')
 p['experiments'][2]['change']='같은 색으로 구분한 여섯 면을 홀수와 짝수로 나눈다. 왼쪽을 미리 정하면 세 곳에만 열쇠가 생긴다. 눈을 보고 정할 때는 여섯 면에 모두 열쇠가 생긴다.'
 edits={
 3:('방금 숫자 오와 삼을 한 쌍씩 골랐죠.','We picked a pair of fives and a pair of threes.'),
 6:('주사위 앞면이 홀수면 왼쪽, 짝수면 오른쪽이 열려요.','Read the front face. Odd opens the left, even the right.'),
 7:('먼저 굴려 볼게요. 넷이 나왔네요.','Roll first. It’s a four.'),
 9:('운을 보고 나서 고르죠. 이게 입력 무작위성이에요.','We see the roll before choosing. That’s input randomness.'),
 14:('결정한 뒤에 결과가 갈리죠. 이걸 출력 무작위성이라고 해요.','Chance acts after we decide. That’s output randomness.'),
 15:('그럼 왼쪽 문에 확률을 미리 써 두면 어떨까요?','Would showing the odds on the left help?'),
 16:('공정한 주사위에서 홀수는 여섯 면 중 셋이에요.','Three of the six equally likely faces are odd.'),
 17:('확률이 반이라도 다음에 넷이 나올지는 모르죠.','Even at fifty percent, a four is still a surprise.'),
 19:('눈에 맞춰 고르면, 여섯 가지 모두 맞힐 수 있죠.','Match the roll and all six cases can win.'),
 20:('오른쪽에 숫자 이가 두 장이죠.','Two twos on the right.'),
 21:('십과 사를 버리자,','Discard the ten and the four.'),
 22:('이가 하나 더 나와요.','Another two appears.'),
 23:('팔 한 쌍과 같이 냅니다.','Play the three twos with two eights.'),
 24:('새로 온 카드 한 장만 따라가 볼게요.','Let’s follow just that new two.'),
 27:('같은 한 장이, 버린 결과이자 다음 선택의 힌트인 거예요.','One card is both a result and a clue for the next choice.'),
 28:('그럼 나중에 굴리면 항상 억울할까요?','Does rolling last always feel unfair?'),
 31:('오른쪽은 홀수면 두 칸, 짝수면 제자리예요.','On the right, odd moves two steps. Even stays put.'),
 32:('둘 다 평균 한 칸이죠. 당장 도착하려면 왼쪽이 안전해요.','Both average one step. Only the left gets us there for sure.'),
 34:('이 팩엔 뭐가 들었을까요?','What’s in the pack?'),
 35:('두 장이 나왔죠. 선택은 내 몫이에요.','Two cards appear. The choice is mine.')}
 for i,(ko,en)in edits.items():p['lines'][i-1].update(ko=ko,en=en)
 proof={}
 for s,obs in zip(p['experiments'],observations,strict=True):
  s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogChoice026.Run · 1080×1080 · 60 fps',settings='앞면 기준 · 주사위 결과와 선택 순서 분리')
  proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 assert check(26,p,inventory())==game['checks']
 assert not (root/'pilot.json').exists() and not (P/'trials/026.json').exists()
 store(plan,p)
 pilot=once(root/'pilot.json',dict(planSha=sha(plan),originalPilotPlan=pre,experiments=proof))
 _,h=narrate.locked(26)
 plate=root/(tested+'.jpg')
 rec=dict(n=26,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(evt),
  runner=sha(P/'pilot026.py'),observations=observations,
  samples={'00001.png':'5와 3 한 쌍씩','00008.png':'눈부터 확인','00010.png':'열쇠 이동','00018.png':'왼쪽에 고정','00024.png':'세 곳만 일치','00027.png':'여섯 곳 일치','00033.png':'두 장 버리기','00037.png':'새로운 2','00045.png':'홀수','00046.png':'짝수'},
  extra=[dict(path=plate.name,sha256=sha(plate),title='두 번째 촬영 49장'),dict(path=win.with_suffix('.jpg').name,sha256=read(win)['photo'],title='손패와 팩')],
  observation='첫 시험에서 10의 첫 숫자가 묻히고 버리는 두 장이 겹쳤다. 숫자 간격을 늘리고 내려놓은 뒤에만 타일을 정렬했다. 주사위의 어느 면을 읽는지 색으로 구분하고 앞면 기준을 대본에 넣었다.',
  remaining='대사에 맞춘 본편 촬영과 음성 검수가 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
 once(P/'trials/026.json',rec);print(h)
if __name__=='__main__':lock()
