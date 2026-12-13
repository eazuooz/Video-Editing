"""Bind the tested order of decisions to an independent example, then lock the read."""
import pilot027 as driver,score027,narrate
from decisions import *
root=Q/'027'
pre='65c5bf625c78d7e0e58706cbe8b7d4ac0ff443e65918d55b436aeee325b39279'
tested='plume027-46d564c7f78fed2b'
observations=[
 '옆으로 90도 돌면 노란 고정 판은 선이 되고 민트색 판은 같은 폭으로 남는다.',
 '위의 두 화면에서 정면을 보려면 아래의 두 카메라에 맞춰 서로 다른 방향으로 돌려야 한다. 오른쪽 판 끝에 벽이 겹친다.',
 '왼쪽 칸에서 벽까지 차고 노란 벽 하나가 내려간 뒤에만 오른쪽으로 퍼진다. 마지막 높이는 칸별 밀도의 비유다.',
 '카메라와 창 사이 한 겹을 세 겹으로 늘리니 창이 어두워진다. 옆 빛을 더하니 연기가 밝아지고 창살 대비가 낮아진다.',
 '같은 세 칸을 비워도 정면에 보이던 진한 창살이 비스듬히 볼 때 흐려진다. 정면 복귀 후 빈 줄만 오른쪽으로 옮긴다.']
def once(path,obj):
 if not path.exists():store(path,obj)
 assert read(path)==obj
 return dict(path=path.name,sha256=sha(path))

def trial():
 f=root/(tested+'.json');r=read(f);cfg=r['inputs']
 assert sha(f)=='2922f33a3b50b8318d45b79fc79ee3547f506f3b5ac0194a7f3502a3c28a30ba'
 assert cfg['plan']==pre and cfg['source']==sha(driver.editor/driver.file)==sha(P/'CatalogPlume027.cs.txt')
 assert cfg['driver']==sha(P/'pilot027.py') and sha(P/'score027.py')==r['scoreSource']
 assert sha(f.with_suffix('.jpg'))==r['sheet']
 assert sha(root/'plume027-8b42e602c8214e1e.json')=='90d2b11da1fe5b997945aa3d2570233fd218c2a2589470881dd50f91d31c700e'
 rows=score027.samples()
 folder=W/tested
 assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
 assert len(rows)==68 and driver.inspect_capture(folder,cfg,rows)==r['frames']
 assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
 assert all(sha(R/name)==value for name,value in cfg['assets'].items())
 return dict(path=f.name,sha256=sha(f)),cfg
def lock():
 cap,cfg=trial()
 plan=planpath(27);assert sha(plan)==pre
 p=read(plan);once(P/'drafts/027-preflight.json',p)
 game=read(P/'trials/027-game.json');assert game['planSha']==pre
 win=root/'windows-238e1877b35c68e1.json'
 evt=root/'fire-events-v1.json';checked=read(evt)
 assert sha(evt)=='626035ce4be83d3b05e471de02404070374b483a7bf430a539a48704579bdfe3' and checked['source']==sha(P/'events027.py')
 assert sha(win)==game['passes'][-1]['sha256']==checked['cuts']
 assert sha(win.with_suffix('.jpg'))==read(win)['photo']
 p.update(status='locked',priorPlanSha=pre,gameShots={})
 details=['건물 밖에서 불을 돌아보는 동안 벽 앞의 흰 연기는 가늘어져 사라지지 않는다.','밤 지붕 위의 어두운 연기를 별도 장면으로 확인한다.','처음의 낮 모닥불로 돌아가 나뭇잎이 지나간 다음 시점 변화와 연기를 본다.']
 for block,obs in zip(checked['samples'],details,strict=True):
  k=block['shot'];c=game['candidates'][k]
  assert len(block['frames'])==c['availableSourceFrames']
  p['gameShots'][k]=dict(clip=p['clip'],start=c['rangeMs'][0]/1000,end=c['rangeMs'][1]/1000,crop=c['square'],observation=obs,sha256=game['clip']['sha256'],localScopeChecked=True,ptsSha=sha(win),eventSha=sha(evt))
 p['notes'][0]='Gabriel Faro의 낮 모닥불과 별도의 밤 지붕 장면 세 구간을 무음으로 사용한다. 실내와 지붕이 이어진 동선으로 단정하지 않는다.'
 for row in game['proposedLines']:p['lines'][row['id']-1].update(row)
 edits={
 6:('처음 위치로 돌아갈게요.','Back to our starting point.'),
 10:('아래 그림을 보세요. 각 카메라의 정면이 다르죠.','Look below. Each camera faces a different way.'),
 13:('지붕 위를 보세요.','Look above the roof.'),
 15:('빈칸끼리만 이으면, 연기가 벽 앞에서 멈추죠.','Link only empty cells and the smoke stops at the wall.'),
 18:('높이로 각 칸의 연기 양을 표시해 볼게요.','Here, taller columns mean denser smoke.'),
 19:('그럼 이 칸들이 어떻게 부드러운 연기로 보일까요?','How do we turn boxes into soft smoke?'),
 20:('카메라에서 창까지 한 줄을 그어 보세요.','Trace a line from the camera to the window.'),
 21:('연기가 찬 칸을 많이 지날수록, 창에서 오는 빛이 약해져요.','Light from the window dims as it travels through more smoke.'),
 26:('정면에선 빈칸을 따라 창살이 또렷이 보이죠.','Straight on, the bars look sharp through the gap.'),
 27:('비스듬히 보면 같은 구멍인데도 연기를 지나야 해요.','At an angle the same opening puts smoke in our line of sight.'),
 30:('다시 모닥불을 보세요.','Back to our campfire.'),
 31:('그림을 돌리면 옆에서도 보여요.','Turn the picture to keep it visible from the side.'),
 32:('퍼진 범위까지 그리려면 공간을 나눌 수도 있죠.','To show how far it spreads, we can divide space into cells.')}
 for i,(ko,en)in edits.items():p['lines'][i-1].update(ko=ko,en=en)
 proof={}
 for s,obs in zip(p['experiments'],observations,strict=True):
  s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogPlume027.Run · 1080×1080 · 60 fps',settings='판 회전 · 연결된 칸 · 투과와 산란 · 빈 통로와 시점')
  proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 assert check(27,p,inventory())==read(P/'trials/027-input.json')['checks']
 assert not (root/'pilot.json').exists() and not (P/'trials/027.json').exists()
 store(plan,p)
 pilot=once(root/'pilot.json',dict(planSha=sha(plan),originalPilotPlan=pre,experiments=proof))
 _,h=narrate.locked(27)
 plate=root/(tested+'.jpg')
 rec=dict(n=27,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(evt),
  runner=sha(P/'pilot027.py'),observations=observations,
  samples={'00001.png':'정면','00007.png':'옆면','00013.png':'회전판','00023.png':'벽 교차','00029.png':'막힌 벽','00033.png':'연결','00045.png':'투과','00049.png':'산란','00055.png':'정면 빈칸','00061.png':'사선','00067.png':'이동'},
  extra=[dict(path=plate.name,sha256=sha(plate),title='대비 보강 후 68장'),dict(path=win.with_suffix('.jpg').name,sha256=read(win)['photo'],title='모닥불과 지붕')],
  observation='첫 컴파일의 중복 분기를 정리했다. 첫 시험에서 창 너머 산 능선만으로 사선과 정면의 차이가 약해 같은 간격의 창살을 추가했다. 빛이 지나가는 구간과 시선을 바꾸는 구간을 따로 확인했다.',
  remaining='대사에 맞춘 본편 촬영과 음성 검수가 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
 once(P/'trials/027.json',rec);print(h)
if __name__=='__main__':lock()
