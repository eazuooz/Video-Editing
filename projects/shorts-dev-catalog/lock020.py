"""Check real sample output and source windows before synthesising the harbor lesson."""
from decisions import *
import pilot020
root=Q/'020'
draft=P/'drafts/020-bounded.json'
obs=[
 '등대에서 본 빨간 점은 가려지고 민트 점은 남는다. 광원축의 첫 깊이는 4.361m이고 빨간 점은 7.697m다. 처음 9번의 황색 섬광을 없애고 5~8번 카메라를 아래로 기울여 판자를 중앙에 놓았다.',
 '같은 울타리의 꺾인 그림자가 격자를 세분하면 작아진다. 같은 광원과 시야에 32×32와 64×64를 썼고 가림 기록은 각각 30칸, 127칸이다.',
 '작아 보이는 뒤 울타리는 그대로 두고 앞 정사각형에만 작은 칸을 적용한다. 움직이며 가까워지면 가로대 사이 빈 곳까지 보인다.',
 '주황빛과 푸른빛을 따로 켜면 탑 그림자의 방향이 반대다. 주황빛 아래 지나는 배에는 추가 깊이 계산을 켠 뒤부터 그림자가 붙는다.',
 '각 채널에 실제로 가린 칸이 2021, 1999, 1997, 2022개다. 바로 전환하면 그림자가 뛰고 혼합하면 두 실루엣이 각기 다른 농도로 보인다.']
def lock():
 import narrate
 f=root/'sample-pilot020-f7a172c41ea3ff13.json';h=sha(f)
 assert h=='4d1719f65f02473a3183702921ff56bb6ba6f0baa00ad31daf3d3fff08ff728f'
 w=read(f);folder=Path(w['capture']);cfg=w['inputs']
 assert cfg==pilot020.inputs() and cfg['plan']==sha(draft)
 assert all(sha(pilot020.editor/k)==v for k,v in cfg['files'].items())
 assert w['checks']==pilot020.measure(folder) and sha(folder/'trace.txt')==w['trace']
 assert len(w['frames'])==150 and all(sha(folder/k)==v for k,v in w['frames'].items())
 assert all(sha(root/k)==v for k,v in w['sheets'].items())
 t=read(P/'trials/020-framing.json')
 assert sha(draft)==t['draftSha'] and sha(Path(t['file']))==t['sha256'] and sha(Path(t['inspection']))==t['inspectionSha']
 source=read(Path(t['file']));p=read(draft)
 prevplan=read(P/'trials/020-source-notes.json')['planDraft'];save=P/'drafts/020-preflight.json'
 if not save.exists():
  assert sha(planpath(20))==prevplan
  with save.open('xb')as fp:fp.write(planpath(20).read_bytes())
 assert sha(save)==prevplan
 p.update(status='locked',gameShots={},priorPlanSha=sha(draft))
 p['lines'][0].update(ko='포켓몬 레전드 제트에이에서 발밑을 보세요. 그늘로 들어가죠?',en='Look down in Pokémon Legends: Z-A. See the runner enter the shade?')
 p['lines'][1].update(ko='해가 움직이면 저 먼 건물의 그림자도 다시 그릴까요?',en='When the sun moves, do we redraw even that distant building’s shadow?')
 p['lines'][20].update(ko='수십 미터요.',en='A few dozen metres.')
 p['lines'][36].update(ko='멀리선 저장한 그림자를 섞죠.',en='In the distance, we blend stored shadows.')
 p['notes'][0]='도심에서 그늘을 지나가는 발밑과 올려다본 건물, 저녁 풍경을 확인했다. 실제 화면은 원리의 관찰 예시다. 항구와 수치는 직접 설계한 모형이다.'
 p['notes'].append('게임 자료는 Slice of Life의 CC 표시 무음본으로 로컬 검수에 한정한다. 제3자 공개 이용 승인과는 구분한다.')
 for k,v in p['gameCandidates'].items():
  a=next(x for x in source['items'] if x['shot']==k)
  assert a['ms']==v['rangeMs'] and a['square']==v['crop'] and len(a['pts'])==v['frameCount']
  meta=read(D/'game'/v['sourceId']/'evidence.json')
  assert meta['author'].strip()=='Slice of Life' and meta['license']=='Creative Commons Attribution license (reuse allowed)' and meta['sha256']==source['source']==v['sourceSha']
  p['gameShots'][k]=dict(clip=v['sourceId'],sha256=v['sourceSha'],start=a['ms'][0]/1000,end=a['ms'][1]/1000,crop=v['crop'],ptsSha=t['sha256'],kind=v['type'],observation=v['observed'][0],localScopeChecked=True,publicApproved=False)
 proof={};cap=dict(path=f.name,sha256=h)
 for j,s in enumerate(p['experiments']):
  s.update(pilot=obs[j],engineVersion=cfg['environment']['version'],recording='CatalogHarbor020.Display · 1080×1080 · 60 fps',settings='HarborStudy020 · RFloat · point sampling')
  proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs[j],capture=cap,diagnostics=cap)
 p['experiments'][4]['result']='두 방향의 그림자를 번갈아 켜고 같은 화면에서 가중치를 섞어 옅어지는 한쪽과 짙어지는 다른 쪽을 대조한다.'
 check(20,p,inventory())
 assert sha(planpath(20))==prevplan or read(planpath(20))==p
 store(planpath(20),p)
 store(root/'pilot.json',dict(planSha=sha(planpath(20)),originalPilotPlan=sha(draft),experiments=proof))
 _,actual=narrate.locked(20)
 store(P/'trials/020.json',dict(n=20,plan=sha(draft),lockedPlan=actual,pilotSha=sha(root/'pilot.json'),config=cfg,proof=f.name,sha256=h,driver=sha(P/'pilot020.py'),observations=obs,priorAttempt='a106074ae050fe5d',visualCheck='초회 150장 및 수정 뒤 대표 25장. 7, 31 대사의 삽입 표는 편집 때 추가한다.',localOnly=True,final=False))
 print(actual)
if __name__=='__main__':lock()
