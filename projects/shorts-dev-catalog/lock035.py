from pilot035 import *
import numpy as np
import narrate
import pilot035 as driver

pre='6b8173aaaabdd8dd26c63bc60cdfef95efbf3e9adff3497754bfdeedff40cf49'
tested='ride035-406ef21d4f3c873d'
prior='ride035-734744c4beabc25a'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='8325e1c5b0a6dafc1f73824976431de83b9f2f6435fa128501d9b3c3b128f42f'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogRide035.cs.txt')
    assert cfg['shader']==sha(P/'Grass032.shader.txt')==sha(editor/'Grass032.shader')
    assert cfg['driver']==sha(P/'pilot035.py') and sha(P/'score035.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==70 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

import score035, numpy as np
from PIL import Image
def markers(folder):
 rows=list(score035.pilot_rows());seen={}
 for i,r in enumerate(rows):
  if r['view']!=1:continue
  pic=np.asarray(Image.open(folder/f'{i:05}.png'),dtype=np.int16).reshape(2,540,1080,3)
  rgb=pic[:,190:405,:,:]
  red,green,blue=np.moveaxis(rgb,-1,0)
  mask=(red>152)&(red>2*green)&(green>2*blue)&(blue<36)&(green>48)
  mask[:,:,:650]=False
  xx=[np.nonzero(m)[1] for m in mask]
  seen[r['speed'],r['tick']]=[int(k.min()) if len(k) else None for k in xx]
 return seen

def measure():
    previous=read(root/(prior+'.json'))
    assert sha(P/'drafts/CatalogRide035-before-bike-fit.cs.txt')==previous['inputs']['source']
    rows=pilot_rows()
    seen=markers(W/tested)
    assert seen==markers(W/prior)
    first={}
    for speed,times in score035.verify().items():
        if '1080' not in speed:continue
        v=int(speed[0])
        first[str(v)]=[min(k for (a,k),x in seen.items() if a==v and x[j]!=None) for j in (0,1)]
        assert first[str(v)]==times
        for j,t in enumerate(times):
            assert seen[v,t-1][j] is None and seen[v,t][j]>=1066
    def im(i):return np.asarray(Image.open(W/tested/f'{i:05}.png'),dtype=np.int16).reshape(2,540,1080,3)
    # The helmet stripe and wheels follow the same rider. Neither track may introduce an extra turn.
    turns={}
    for k,s in enumerate(rows):
        if s['view']!=2:continue
        a=im(k)
        turns[s['tick']]=bool(np.count_nonzero(np.any(a[0]!=a[1],axis=2))<=4)
    assert [t for t,x in turns.items()if not x]==[31,35,66,74]
    def nextwall(i):
        a=im(i)[:,100:240,:,:]
        r,g,b=np.moveaxis(a,-1,0)
        return list(map(int,((g>r*1.85)&(b<g)&(g>72)).sum(axis=(1,2))))
    room={str(i):nextwall(i) for i in [51,54,57,58,60]}
    assert room['51'][0]>1000 and room['51'][1]==room['54'][1]==0
    assert room['60'][1]>room['58'][1]>room['57'][1]>0
    assert np.array_equal(im(66)[1,60:150],im(69)[1,60:150])
    return dict(checked=len(rows),coneStart=first,turnPanelsWithinFourPixels={str(k):v for k,v in turns.items()},greenWall=room,initialShot=sha(root/(prior+'.json')))
def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(35);p=read(P/'drafts/035-shot-map.json')
    assert sha(P/'drafts/035-shot-map.json')==pre
    win=root/'windows-8fa2f3a3d0ed4ee1.json';frames=read(win)
    assert sha(win)==cfg['game'] and frames['photo']==sha(win.with_suffix('.jpg')) and frames['scale']=='1/1000'
    survey=read(P/'trials/035-camera-survey.json');source=survey['source']
    assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['header']['video']
    assert survey['credit'] in p['notes']
    selection={}
    for event in frames['items']:
        key=event['shot'];spec=p['gameCandidates'][key]
        first,last=event['rangeMs']
        assert spec['rangeSeconds']==[first/1000,last/1000]
        pts=event['pts']
        assert pts and pts[0]>=first and pts[-1]<last and all(y-x in (16,17)for x,y in zip(pts,pts[1:]))
        selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first/1000,end=last/1000,
           cuts=[dict(window=key,viewport=event['viewport'],pts=pts)],observation=spec['observation'],
           localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    for i,ko,en in [
        (1,'다음 발판을 더 일찍 보려면 어떻게 할까요?', 'How can we see the next platform sooner?'),
        (2,'셀레스트의 다리를 보세요.', 'Watch the bridge in Celeste.'),
        (3,'다리 대신 같은 길을 달리는 자전거로 비교해 볼게요.', 'Let’s test this with one bike on the same road.'),
        (4,'위아래 모두 화면에 길이 열두 미터씩 보여요.', 'Both views show twelve meters of road.'),
        (8,'위아래 자전거는 모두 일 초에 육 미터씩 가요.', 'Both bikes move six meters a second.'),
        (10,'일 초에 육 미터니까, 삼 미터를 더 보면 반 초를 버는 거예요.', 'At six meters a second, seeing three meters farther buys half a second.'),
        (11,'대신 뒤쪽은 삼 미터 덜 보여요.', 'But you lose three meters behind you.'),
        (12,'더 빨리 달리면, 같은 거리도 더 빨리 지나쳐요.', 'When you go faster, you cover that extra distance sooner.'),
        (13,'그래서 속도가 오르면 앞길을 더 보여 주기도 해요.', 'So a camera can show more of the road as you speed up.'),
        (15,'발판에서 살짝 돌아서도 시야를 바꿔야 할까요?', 'Should the view switch for a tiny turn on a platform?'),
        (17,'위쪽은 앞뒤로 방향을 바꿀 때마다 화면이 확 움직여요.', 'The top view snaps back and forth with every change in direction.'),
        (18,'아래쪽은 뒤로 일 미터를 가야 시야가 바뀌어요.', 'The bottom view waits for one meter of travel in reverse.'),
        (20,'계속 물러나면, 그때 뒤쪽 길을 보여 줘요.', 'Keep backing up and the camera shows the road behind you.'),
        (21,'다음 방을 미리 보여 주고 싶지 않다면요?', 'What if the next room should stay hidden?'),
        (22,'위쪽을 보세요. 문에 닿기도 전에 초록 방이 보여요.', 'On top, we can already see the green room before reaching the door.'),
        (23,'아래쪽은 화면 끝을 노란 문에 걸어 뒀어요.', 'The bottom view stops at the yellow doorway.'),
        (24,'앞바퀴가 닿을 때 풀어 주면, 그제야 방이 나타나요.', 'Release the camera as the front tire reaches the door. Now the room appears.'),
        (26,'첫 표지를 지날 때, 다음 표지도 보여야 한다고 해 봐요.', 'Suppose we need to see the next marker as we pass the first.'),
        (27,'둘이 함께 보이는 자리에 아래쪽 카메라를 세웠어요.', 'We parked the lower camera where both markers stay in view.'),
        (31,'앞을 더 비추면 다음 발판이 일찍 보여요.', 'Show more ahead to see the next platform earlier.'),
        (32,'둘 다 보이면 화면은 잠시 멈춰도 되죠.', 'When both are visible, the camera can hold still.')
    ]:p['lines'][i-1].update(ko=ko,en=en)
    p['experiments'][2].update(question='문 너머의 방을 언제 보여 줄까?',change='시야 끝을 문턱에 고정한다. 앞바퀴가 문에 닿으면 48틱에 걸쳐 시야를 옆 방으로 옮긴다.')
    observations=[
    '화면 폭은 위아래 각각 12미터다. 초속 6미터일 때 아래는 91틱, 위는 121틱에 주황색 첫 화소가 보였다. 속도가 초속 9미터면 이 차이는 20틱이다.',
    '반 미터만 물러나면 위쪽 시야만 두 번 반전된다. 길게 물러나면 위는 66틱, 아래는 75틱에 뒤쪽을 비춘다.',
    '앞바퀴가 닿을 때까지 아래 화면에 초록색 방이 보이지 않는다. 100틱 이후 드러나는 면적이 커진다.',
    '두 표지가 들어온 다음 아래의 시야를 고정했다. 위쪽은 길을 따라가며 첫 표지가 사라지고 아래에는 계속 남는다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogRide035.Run · 1080×1080 · 60 fps',settings='직교 렌즈 두 대 · 가로 12미터 · 같은 자전거와 표지 · 시야와 노출 시점 비교')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(35,p,inventory())==read(P/'trials/035-input.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/035.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(35)
    plate=root/(tested+'.jpg')
    rec=dict(n=35,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot035.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(12,'출발'),(15,'경계'),(16,'아래 먼저'),(19,'위는 아직'),(21,'위에도 보임'),(28,'빠른 속도'),(38,'살짝 후진'),(40,'복귀'),(44,'아직 1미터 미만'),(45,'방향 전환'),(51,'문 앞'),(54,'앞바퀴 접촉'),(58,'방이 드러남'),(60,'통과'),(63,'표지 두 곳'),(69,'도로 끝')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='같은 자전거와 두 시야'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='셀레스트 가로 구도 네 곳')],
       rejected=[dict(key=f,sha256=sha(root/(f+'.json'))) for f in [prior,'ride035-1eb7b60c1658ed1e']],
       observation='첫 자전거의 손잡이 방향과 손발 접촉을 바로잡고 다음 방 화살표를 진행 방향으로 돌렸다. 결승점 바깥의 나무를 없앴다. 앞선 두 시험 기록의 대본 해시가 034를 가리켜 버리고, 035 대본과 같은 설정으로 시험한 촬영만 채택했다.',
       remaining='음성 검수, 본 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/035.json',rec);print(h)
if __name__=='__main__':lock()
