"""Lock footage and the pilot only after reviewing the six native mirror experiments and their source frames."""
from decisions import *
import pilot030 as driver, score030, narrate
from PIL import Image
import numpy as np

root=Q/'030'
pre='44d4441cf9f154645ee4de7eb39c43442f1e45ba509959b39d051a99deebb51d'
tested='mirror030-0170bbac94ff7cce'
def once(path,obj):
 if not path.exists():store(path,obj)
 assert read(path)==obj
 return dict(path=path.name,sha256=sha(path))

def trial():
 f=root/(tested+'.json');r=read(f);cfg=r['inputs']
 assert sha(f)=='20176c85ee4c73915e6c708bc5ed587b2f5cd531df91e4f6f78874a0ba5a966b'
 assert cfg['plan']==pre and cfg['source']==sha(driver.editor/driver.file)==sha(P/'CatalogMirror030.cs.txt')
 assert cfg['shader']==sha(P/'Mirror030.shader.txt')==sha(driver.editor/'Mirror030.shader')
 assert cfg['driver']==sha(P/'pilot030.py') and sha(P/'score030.py')==r['scoreSource']
 assert sha(f.with_suffix('.jpg'))==r['sheet']
 rows=score030.samples()
 folder=W/tested
 assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
 assert len(rows)==69 and driver.inspect_capture(folder,cfg,rows)==r['frames']
 assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
 assert all(sha(R/name)==value for name,value in cfg['assets'].items())
 return dict(path=f.name,sha256=sha(f)),cfg

def measure():
 def frame(i):
  with Image.open(W/tested/f'{i:05}.png')as img:return np.array(img,dtype=np.int16)
 def red(i,rect):
  a,b,c,d=rect
  p=frame(i)[b:d,a:c]
  y,x=np.where((p[:,:,0]>175)&(p[:,:,1]<84)&(p[:,:,2]<133))
  if not len(x):return [0]
  return [len(x),int(x.min())+a,int(x.max())+a,int(y.min())+b,int(y.max())+b]
 def whiteSteps(l):
  a=frame(31)[282:792,l:l+509]
  y,x=np.where((a[:,:,0]>225)&(a[:,:,1]>225)&(a[:,:,2]>225))
  return len(set([min(x[y==k])for k in set(y)]))
 r=(550,430,775,610)
 allPixels=(0,0,1080,1080)
 first,last=red(2,r),red(5,allPixels)
 assert first==red(22,r) and last==red(25,allPixels)
 assert first[0]>3600 and last[0]>5000 and last[1]>880 and last[2]<995
 assert red(50,r)==[0] and red(50,allPixels)[0]>40000
 steps=[whiteSteps(i) for i in (20,551)]
 assert steps==[9,5],steps
 def shift(i):
  return red(i,(20,370,530,700))[1]-(red(i,(551,370,1060,700))[1]-531)
 delays=[shift(j) for j in (35,36,37,38)]
 assert max(abs(k)for k in delays[:2])<2 and 7<=delays[2]==delays[3]<=14
 panels=[];close=[]
 for i in (51,52,53):
  p=frame(i)
  panels.append(p[286:785,23:526])
  close.append(p[286:785,555:1054])
 diff=np.abs(close[0]-close[-1])
 assert np.max(diff)<=1 and np.mean(diff)<.01
 assert np.mean(abs(panels[0]-panels[-1]))>10
 hit=[red(j,r)[0] for j in (55,56,57,58)]
 assert hit[0]==0 and 0<hit[1]<hit[2]==hit[3] and hit[2]>3000
 water=[red(i,(0,710,1080,1080))[0]for i in (59,60,61)]
 assert min(water)>2600
 outside=[[red(i,(0,270,539,800))[0],red(i,(540,270,1080,800))[0]] for i in (65,66,67,68)]
 assert red(64,allPixels)==[0] and all(a>2700 and b==0 for a,b in outside)
 return dict(projections=[first,last],whiteEdgeSteps=steps,delayDisplacement=delays,
             parallaxMean=round(float(np.mean(abs(panels[0]-panels[-1]))),3),
             fixedProbeMaxChannelStep=int(np.max(diff)),fixedProbeMean=round(float(np.mean(diff)),6),screenHit=hit,water=water,redBeyondView=outside)

def lock():
 cap,cfg=trial();pixels=measure()
 plan=planpath(30);assert sha(plan)==pre
 p=read(plan);assert sha(P/'drafts/030-crops.json')==pre
 game=read(P/'trials/030-game.json');assert game['planSha']==pre
 for each in game['passes']:
  f=root/each['path']
  assert sha(f)==each['sha256'] and sha(f.with_suffix('.jpg'))==each['sheet']
 win=root/game['passes'][-1]['path']
 assert read(win)['header']['driver']==sha(P/'window030c.py')
 assert game['selected']==p['gameCandidates']
 for c in game['selected'].values():
  for cut in c['cuts']:
   choice=next(j for j in read(win)['items'] if j['shot']==cut['window'])
   assert cut['square']==choice['square'] and cut['pts']==[n for n in choice['pts'] if cut['pts'][0]<=n<=cut['pts'][-1]]
 p.update(status='locked',priorPlanSha=pre,gameShots=p.pop('gameCandidates'))
 observations=['가방이 화면 오른쪽을 벗어나도 거울 안에는 빨간 면이 5303픽셀 남는다. 위로 올라가도 두 인물이 같은 쪽에서 거울을 향해 걸어온다.',
  '거울 앞뒤로 각각 4미터에 둔 카메라를 연결했다. 반사 시점에서 렌더한 가방이 복제한 방과 같은 화면 좌표에 맺힌다.',
  '노란 등은 움직이지 않는다. 왼쪽에서 네 번째이던 칸이 거울 쪽에서 보면 세 번째로 달라진다. 보라색 등은 새로 범위에 들어온다.',
  '흰 끈의 왼쪽 경계가 9단에서 5단으로 거칠어진다. 같은 자세를 멈춰 한 프레임 앞선 그림과 비교하니 가방 경계가 확대 화면에서 9픽셀 차이 난다. 분홍색 상자는 면 뒤를 잘라야 사라진다.',
  '무인 상태로 찍은 여섯 방향의 방을 구형 손잡이와 평면에 비췄다. 사람이 들어와도 나타나지 않는다. 두 카메라 위치에서 비교하니 실시간 반사의 액자는 옮겨가고 고정 사진은 색의 반올림 오차만 남는다.',
  '색과 깊이를 함께 읽어 거울과 수면에서 빨간 면을 찾았다. 화면 밖에서는 같은 조건에 평면 반사만 가방이 남았다. 가장자리를 흐려도 화면 반사 쪽 빨간 면은 0픽셀이다.']
 proof={}
 for s,obs in zip(p['experiments'],observations,strict=True):
  s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogMirror030.Run · 1080×1080 · 60 fps',settings='대칭 복제 · 두 번째 시점 · 조명 구역 · 픽셀과 갱신 · 정적 큐브맵 · 색과 깊이')
  proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 assert check(30,p,inventory())==read(P/'trials/030-input.json')['checks']
 assert not (root/'pilot.json').exists() and not (P/'trials/030.json').exists()
 store(plan,p)
 pilot=once(root/'pilot.json',dict(planSha=sha(plan),originalPilotPlan=pre,experiments=proof))
 _,h=narrate.locked(30)
 plate=root/(tested+'.jpg')
 rec=dict(n=30,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
  runner=sha(P/'pilot030.py'),observations=observations,pixelChecks=pixels,
  samples={f'{i:05}.png':label for i,label in [(2,'앞과 거울'),(5,'거울에만 남음'),(9,'위에서'),(19,'대칭 시점'),(25,'반사 카메라'),(28,'네 번째 칸'),(29,'세 번째 칸'),(31,'가방 끈'),(38,'한 장 전'),(39,'면 뒤 상자'),(44,'여섯 방향'),(46,'손잡이'),(53,'가까운 벽'),(58,'색과 깊이'),(60,'수면'),(68,'화면 밖 비교')]},
  extra=[dict(path=plate.name,sha256=sha(plate),title='여섯 가지 반사 실험'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='게임 구도 대조')],
  rejected=[dict(key=k,sha256=sha(root/(k+'.json')))for k in ('mirror030-456035a0c9a25cc7','mirror030-1dd77a12639e88b9')],
  observation='첫 촬영에서 거울과 수면의 위아래가 뒤집혔고 인물이 옆으로 미끄러졌다. 텍스처 좌표와 보행 축을 바로잡고 수면 시야를 넓혔다. 두 번째 촬영과 비교해 세 번째에는 위에서 봐도 오른쪽 인물이 오른쪽에 있고 화면 밖 가방을 같은 위치에서 대조한다.',
  remaining='음성 검수와 실제 길이에 맞춘 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
 once(P/'trials/030.json',rec);print(h)
if __name__=='__main__':lock()
