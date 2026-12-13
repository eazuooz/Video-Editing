"""Bind the measured direction experiments to the independent Shadow Tactics footage."""
from decisions import *
import pilot031 as driver, score031, narrate
from PIL import Image
import csv,numpy as np

root=Q/'031'
pre='64715a5a922501b1b5647a855f161cf2cfaafdb159f1622d886494d3a4e6da29'
tested='dot031-c900748a9b101935'
def once(path,obj):
 if not path.exists():store(path,obj)
 assert read(path)==obj
 return dict(path=path.name,sha256=sha(path))

def trial():
 f=root/(tested+'.json');r=read(f);cfg=r['inputs']
 assert sha(f)=='dd6b7d364d90249940506477232a4926e0210e3c5cad3e25ecc499bca83a0965'
 assert cfg['plan']==pre and cfg['source']==sha(driver.editor/driver.file)==sha(P/'CatalogDot031.cs.txt')
 assert cfg['shader']==sha(P/'Dot031.shader.txt')==sha(driver.editor/'Dot031.shader')
 assert cfg['driver']==sha(P/'pilot031.py') and sha(P/'score031.py')==r['scoreSource']
 assert sha(f.with_suffix('.jpg'))==r['sheet']
 rows=driver.pilot_rows()
 folder=W/tested
 assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
 assert len(rows)==117 and driver.inspect_capture(folder,cfg,rows)==r['frames']
 assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
 assert all(sha(R/name)==value for name,value in cfg['assets'].items())
 return dict(path=f.name,sha256=sha(f)),cfg

def measure():
 earlier='dot031-42f94c91dc70a858'
 old=read(root/(earlier+'.json'))['frames']
 after=read(root/(tested+'.json'))['frames']
 rows=driver.pilot_rows()
 changes=[j for j,name in enumerate(old) if old[name]!=after[name]]
 assert changes==[j for j,r in enumerate(rows) if r['view']==3]
 counts=[]
 for key in (earlier,tested):
  with Image.open(W/key/'00107.png')as im:
   trace=np.asarray(im,dtype='int16')[420:644,714,1]
   counts.append(int((np.abs(np.diff(trace))>35).sum()))
 assert counts==[56,0]
 record=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
 assert [record[i]['signal'] for i in (45,111,112,113,114,70,115,75,116,80)]==[
  'visible','angle','wall','visible','range','hall','garden','garden','hall','hall']
 assert [float(record[i]['span'])for i in (90,96,101)]==[.36,.72,0]
 assert [float(record[i]['direct'])for i in (90,96,101)]==[1,.5,0]
 assert [float(record[i]['heading'])for i in (70,75)]==[0.,0.]
 assert [float(record[i]['gait'])for i in (67,70,75,80)]==[0.,1.,1.,0.]
 return dict(checked=len(rows),tileTransitions=counts,tileScan='107 x714 y420:644 green abs(delta)>35',
             correctedD3=changes,unchanged=len(rows)-len(changes),trace=[record[i] for i in (6,11,16,23,29,34,45,111,112,113,114,70,115,75,116,80,90,96,101)])

def lock():
 cap,cfg=trial()
 pixels=measure()
 plan=planpath(31);p=read(plan)
 assert sha(plan)==pre==sha(P/'drafts/031-framing.json')
 win=root/'windows-51ec02d4b2b7a3.json'
 frames=read(win)
 assert sha(win)==read(P/'trials/031-framing.json')['passes'][-1]['sha256']
 assert frames['scale']=='1/15360' and frames['photo']==sha(win.with_suffix('.jpg'))
 source=read(P/'trials/031-game-survey.json')['source']
 assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['header']['video']
 # These intervals are crop-safe source windows. The exact edit follows the recorded speech.
 selection={}
 for key,(first,last,note) in zip(('G1','G2','G3'),[
   (191,199.5,'초록 영역이 켜졌다가 꺼지며 수레 아래 길 일부에 다시 나타난다. 이동 한 번으로 생겼다고 설명하지 않는다.'),
   (220.7,227,'수레와 바위 사이 길에 초록색이 나타난다. 화면이 크게 움직이기 전에 끊는다.'),
   (372.9,382.5,'길에 서 있는 인물 주변에서 초록색의 방향이 달라진다. 시야 구현의 내부 수치는 추정하지 않는다.')],strict=True):
  spec=p['gameCandidates'][key]
  event=next(c for c in frames['items'] if c['shot']==spec['window'])
  pts=[v for v in event['pts'] if round(first*15360)<=v<round(last*15360)]
  assert len(pts)==round((last-first)*60) and all(y-x==256 for x,y in zip(pts,pts[1:]))
  assert event['square']==spec['square']
  selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first,end=last,
   cuts=[dict(window=event['shot'],square=event['square'],pts=pts)],observation=note,
   localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
 p.pop('gameCandidates')
 p.update(status='locked',priorPlanSha=pre,gameShots=selection)
 # Name the centre marker so that a foot reaching over the line is not a crossing.
 for i,ko,en in [
   (6,'노란 끝에서 파란 선까지 수직으로 내려요. 밑에 생긴 게 그림자예요.','Drop a perpendicular from the yellow tip. Call the length below it a shadow.'),
   (9,'두 화살표의 길이가 모두 일이면, 이 값이 바로 내적이에요.','When both arrows have length one, this number is their dot product.'),
   (13,'멀리 비껴섰는데도, 그림자는 아까 정면에 있을 때보다 길어요.','Far off to the side, the shadow is longer than it was straight ahead.'),
   (16,'경계까지 돌아오면 그림자 길이는 절반이에요.','At the boundary the shadow measures one half.'),
   (23,'파란 화살표가 정원 쪽이에요. 발밑의 노란 점을 보세요.','Blue points to the garden. Watch the yellow dot at the feet.'),
   (25,'고개만 봐서는 문을 건넜는지 알 수 없어요.','You cannot tell if someone crossed just by looking at their face.'),
   (26,'노란 점이 문턱을 넘을 때, 움직인 방향과 파란 화살표의 내적을 구해요.','When the dot crosses, take the dot product of the direction of motion and the blue arrow.'),
   (27,'앞으로 가면 양수라서 정원, 뒷걸음으로 돌아오면 음수라서 방이죠.','Here forward is positive, into the garden. Backing up is negative, into the hall.'),
   (28,'문턱만 밟고 돌아서면, 방 이름은 그대로예요.','Touch the line and turn back. The room stays the same.'),
   (33,'같은 빛을 비스듬히 비추면 더 넓게 퍼져서, 한 곳은 어두워져요.','Tilt the same beam. It spreads over more area, so one spot gets less light.'),
   (35,'빛을 등지면 내적이 음수예요. 이때 직접 받는 빛은 영이죠.','When the surface faces away, the dot product is negative. It gets no direct light.')
 ]:
  p['lines'][i-1].update(ko=ko,en=en)
 observations=['수선의 발과 밑변을 이어 길이가 1에서 0으로 줄고 반대편에서 부호가 바뀌는 모습을 확인했다.',
  '멀리 선 손님의 원래 그림자 1.71이 길이를 맞추자 0.34가 된다. 60도와 60.06도, 벽이 반쯤 올라왔을 때와 반경 6을 넘는 순간을 따로 촬영했다.',
  '발밑 기준점이 문을 통과할 때만 구역이 바뀐다. 70번과 75번의 얼굴 방향은 같고 이동 화살표는 반대다. 문턱에 닿았다 돌아오면 방에 머문다.',
  '정면과 60도에서 같은 광선 다발이 접평면에 닿은 폭은 0.36과 0.72였다. 직접광 계수는 1과 0.5이고 120도에서는 0이다.']
 proof={}
 for s,obs in zip(p['experiments'],observations,strict=True):
  s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogDot031.Run · 1080×1080 · 60 fps',settings='길이와 방향 · 부채꼴과 가림 · 문턱 통과 · 확산광')
  proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 assert check(31,p,inventory())==read(P/'trials/031-input.json')['checks']
 assert not (root/'pilot.json').exists() and not (P/'trials/031.json').exists()
 store(plan,p)
 pilot=once(root/'pilot.json',dict(planSha=sha(plan),originalPilotPlan=pre,experiments=proof))
 _,h=narrate.locked(31)
 plate=root/(tested+'.jpg')
 rec=dict(n=31,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
  runner=sha(P/'pilot031.py'),observations=observations,pixelChecks=pixels,
  samples={f'{i:05}.png':label for i,label in [(0,'같은 방향'),(6,'수선'),(16,'반대'),(23,'정면'),(29,'길이 보정 전'),(34,'길이 보정 후'),(45,'60도'),(111,'60.06도'),(112,'가림'),(113,'거리 안'),(114,'거리 밖'),(107,'정원'),(70,'진입'),(75,'후진'),(80,'접촉만'),(90,'정면광'),(96,'60도 빛'),(101,'등진 점')]},
  extra=[dict(path=plate.name,sha256=sha(plate),title='방향 실험'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='실제 게임 시야 변화')],
  rejected=[dict(key=k,sha256=sha(root/(k+'.json')))for k in ('dot031-1e9c550b542b676d','dot031-10ffefd25f73f157','dot031-42f94c91dc70a858')],
  observation='초기 두 번의 촬영에 030번 대본 해시가 기록돼 제외했다. 로봇 화살표를 키우고 왼쪽 아래에 확대했다. 정지한 자세와 걸음을 구분했다. 세 번째에는 정원 타일이 깜박여 잔디를 낮췄다. 나머지 89장의 해시가 그대로다.',
  remaining='음성 검수와 실제 길이에 맞춘 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
 once(P/'trials/031.json',rec);print(h)
if __name__=='__main__':lock()
