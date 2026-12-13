"""Lock footage and the pilot only after reviewing physical frames and the distance test."""
from decisions import *
import pilot029 as driver, score029, narrate
from PIL import Image
import numpy as np

root=Q/'029'
pre='d7c0173a6c5b9da25390bb2e17d73805cdd962e3c8476db3d165b3adad27885f'
tested='hair029-c3a71ac7dbe1693f'
def once(path,obj):
 if not path.exists():store(path,obj)
 assert read(path)==obj
 return dict(path=path.name,sha256=sha(path))

def trial():
 f=root/(tested+'.json');r=read(f);cfg=r['inputs']
 assert sha(f)=='9e36f2eb07e2ccb8ba50cd41a21b66f75615aabca96e64fee076e526166b4845'
 assert cfg['plan']==pre and cfg['source']==sha(driver.editor/driver.file)==sha(P/'CatalogHair029.cs.txt')
 assert cfg['alpha']==sha(P/'HairCard029.shader.txt')==sha(driver.editor/'HairCard029.shader')
 assert cfg['driver']==sha(P/'pilot029.py') and sha(P/'score029.py')==r['scoreSource']
 assert sha(f.with_suffix('.jpg'))==r['sheet']
 rows=score029.samples()
 folder=W/tested
 assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
 assert len(rows)==69 and driver.inspect_capture(folder,cfg,rows)==r['frames']
 assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
 assert all(sha(R/name)==value for name,value in cfg['assets'].items())
 return dict(path=f.name,sha256=sha(f)),cfg

def measure():
 def frame(i):
  with Image.open(W/tested/f'{i:05}.png')as img:return np.array(img,dtype=np.int16)
 def coverage(i):
  p=frame(i)[519:622,300:480]
  return round(float(((p[:,:,0]>190)&(p[:,:,1]>105)&(p[:,:,2]<104)).mean()),4)
 fill=[coverage(i)for i in (53,56,59)]
 assert fill[0]-fill[1]>.31 and abs(fill[0]-fill[2])<.04,fill
 def red(i):
  p=frame(i)[530:970,345:566]
  y,x=np.where((p[:,:,0]>211)&(p[:,:,1]<84)&(p[:,:,2]<115))
  # The chord can get longer as the tip moves out. Measure the deepest red pixel, not the area.
  if not x.size:return (0,0)
  unit=43.5/1080
  depth=10-np.hypot((x+345.5-540)*unit-5,(y+530.5-540)*unit-11.1).min()
  return int(x.size),round(float(depth),3)
 blocked,depth=map(list,zip(*(red(i) for i in (19,23,29,39))))
 assert blocked[0]==blocked[-1]==0 and min(blocked[1:3])>500,blocked
 assert 3.<depth[1]<3.5 and 1.56<depth[2]<2.07,depth
 return dict(coverage=fill,redPixels=blocked,deepestRed=depth,band=[300,519,480,622],section=[345,530,566,970])

def lock():
 cap,cfg=trial();pixels=measure()
 plan=planpath(29);assert sha(plan)==pre
 p=read(plan);assert sha(P/'drafts/029-crops.json')==pre
 game=read(P/'trials/029-game.json');assert game['planSha']==pre
 win=root/game['passes'][0]['path']
 evt=root/'hair-events-v1.json';checked=read(evt)
 assert sha(evt)==game['passes'][1]['sha256'] and checked['source']==sha(P/'events029.py')
 assert sha(win)==game['passes'][0]['sha256']==checked['cuts']
 assert sha(win.with_suffix('.jpg'))==read(win)['photo']
 p.update(status='locked',priorPlanSha=pre,gameShots={})
 for k,c in game['candidates'].items():
  block=next(x for x in checked['samples'] if x['shot']==c['window'])
  assert len([r for r in block['frames']if c['firstPts']<=r[0]<=c['lastPts']])==c['availableSourceFrames']
  p['gameShots'][k]=dict(clip=p['clip'],start=c['rangeMs'][0]/1000,end=c['rangeMs'][1]/1000,crop=c['square'],observation=c['observation'],sha256=game['clip']['sha256'],localScopeChecked=True,ptsSha=sha(win),eventSha=sha(evt))
 observations=['머리 관절을 돌려도 주황색 덩어리의 모양은 그대로다. 카드 옆면에서 정면으로 돌리며 금색 틈에 뒤쪽의 주황색과 보라색이 보인다.',
  '짧은 선은 파란 어깨 위에서 멈춘다. 같은 각도로 긴 선을 돌리면 파란 원 안의 선은 빨갛다. 끝점이 경계까지 나와도 빨간 구간이 있다.',
  '40마디를 둥글게 구부리면 어깨 안의 빨간 부분이 사라진다. 계산한 중심선과 주변의 길이가 다른 가닥을 구분했다.',
  '거리를 고정하고 30가닥 중 10개를 남겼다. 남은 가닥의 폭을 세 배로 키우면 빈틈이 줄어든다. 단면에서 바람에 밀린 모양을 만들면 어깨에서 떨어지는 지점이 아래로 옮겨간다.']
 proof={}
 for s,obs in zip(p['experiments'],observations,strict=True):
  s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogHair029.Run · 1080×1080 · 60 fps',settings='머리 관절과 자체 모형 · 세 겹의 알파 무늬 · 어깨 단면 · 거리별 굵기')
  proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 assert check(29,p,inventory())==read(P/'trials/029-input.json')['checks']
 assert not (root/'pilot.json').exists() and not (P/'trials/029.json').exists()
 store(plan,p)
 pilot=once(root/'pilot.json',dict(planSha=sha(plan),originalPilotPlan=pre,experiments=proof))
 _,h=narrate.locked(29)
 plate=root/(tested+'.jpg')
 rec=dict(n=29,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(evt),
  runner=sha(P/'pilot029.py'),observations=observations,pixelChecks=pixels,
  samples={'00000.png':'점토','00005.png':'회전','00008.png':'판 한 장','00014.png':'세 겹','00019.png':'짧은 머리','00023.png':'어깨 속','00029.png':'끝만 보정','00039.png':'중간도 보정','00044.png':'가닥 추가','00053.png':'멀리서','00056.png':'가닥 줄이기','00059.png':'굵게','00065.png':'바람 예시'},
  extra=[dict(path=plate.name,sha256=sha(plate),title='어깨 단면과 거리 실험'),dict(path=win.with_suffix('.jpg').name,sha256=read(win)['photo'],title='독립 게임 관찰 범위')],
  rejected=dict(key='hair029-8e6f4ab6e262bafe',sha256=sha(root/'hair029-8e6f4ab6e262bafe.json')),
  observation='첫 시험에서 머리카락이 눈 앞에 매달려 보였다. 뿌리를 머리에 모으고 옆으로 내린 뒤, 어깨에 닿는 주된 가닥과 길이가 다른 주변 가닥을 구분했다.',
  remaining='음성 검수와 실제 길이에 맞춘 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
 once(P/'trials/029.json',rec);print(h)
if __name__=='__main__':lock()
