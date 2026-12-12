"""Tie 020 dialogue to an unobstructed move from a patch of grass into a cast shadow."""
from decisions import *
from PIL import Image,ImageDraw
from fractions import Fraction
import av
cues={
 1:('포켓몬 레전드 제트에이에서 발밑을 보세요. 햇빛을 받다가 그늘로 들어가죠?', 'Watch the ground in Pokémon Legends: Z-A. See the runner move from sun into shade?'),
 2:('해가 움직이면 저 멀리 건물의 그림자도 다시 그릴까요?', 'When the sun moves, must every distant building cast a new shadow?'),
 7:('불빛이 보는 화면을 칸으로 나눠요. 칸마다 맨 앞에 보이는 것의 깊이를 적습니다.', 'Divide the view from the light into cells. Record the depth of the first surface in each one.'),
 9:('빛이 보는 방향으로 재면, 여기엔 울타리의 깊이가 찍혀요.', 'Measured along the light camera’s forward axis, this cell holds the depth of the fence.'),
 10:('같은 칸에 들어오는 바닥은 그보다 뒤에 있죠? 그러니 빛이 못 닿아요.', 'The ground in that same cell is farther back, so the light cannot reach it.'),
 11:('도시에 비치는 햇살은 거의 나란해요. 나란한 빛으로 바꿔 보니, 발밑 그림자가 계단처럼 꺾이죠?', 'Sunlight reaches the city in nearly parallel rays. Switch to parallel light and look at the steps along the shadow.'),
 18:('두 구역 모두 가로로 예순네 칸이에요. 가까운 쪽은 더 좁은 땅을 덮죠?', 'Each grid is sixty-four cells across. The one nearby covers less ground.'),
 20:('여러 구역을 잇는 이 방법을 캐스케이드 그림자 맵이라고 해요. 제작진은 이걸 어디까지 썼을까요?', 'That chain of grids is called cascaded shadow mapping. How far did the developers use it?'),
 21:('카메라 앞 수십 미터까지요.', 'Only a few dozen metres from the camera.'),
 22:('그럼 그 너머 건물은요?', 'What about buildings beyond that?'),
 23:('항구에선 먼저 움직이지 않는 조명 두 개로 시험해 볼게요.', 'Back at the harbour, try two fixed lights.'),
 35:('곧바로 바꾸면 그림자가 툭 튀어요. 섞으면 변화가 덜 눈에 띄죠.','Switch abruptly and the shadows pop. Blending makes the change less noticeable.'),
 36:('도시의 그림자를 전부 다시 그리는 대신, 가까운 곳만 자주 계산하는 거예요.', 'Update nearby shadows frequently without redrawing every shadow in the city.'),
 37:('멀리선 저장한 그림자를 섞으면 되니까요.', 'In the distance they can blend the stored shadows.')}
ranges=[
 ('G1','G1',1045800,1056080,[1,2],'햇빛을 받은 잔디 위에서 방향을 틀고 그늘을 가로질러 밝은 도로와 건물로 돌아온다.'),
 ('G2','G2a',1123390,1125600,[21],'말풍선이 왼쪽으로 빠진 뒤 거리 앞쪽에서 인도와 건물 쪽으로 달린다. 구현 범위는 발표 설명에 근거하며 화면으로 거리를 재지 않는다.'),
 ('G3','G2b',1128850,1131830,[22],'건물 창문을 올려다본다. 시점이 돌아오기 전에 끊어 앞뒤 전환을 피한다.'),
 ('G4','G3',1677720,1681980,[37],'석양에 길을 건너 코너 가까이에서 건물 쪽으로 돈다. 대화를 제외한다.')]
def run():
 base=P/'plans/020.json';p=read(base);source=P/'trials/020-game.json';e=read(source);m=e['gameCandidate'];assert sha(base)==e['planSha']
 w=Q/'020/windows-d26b71ee0c24fd40.json'
 assert sha(w)=='2a0f74367b77c239b4242d36f3da35f5faa468174e47a135c9e6c569e717bfc0'
 a=read(w);assert sha(w.with_suffix('.jpg'))==a['photo'] and a['header']['game']==sha(source)
 video=D/'game'/m['id']/m['name'];assert sha(video)==a['header']['video']
 chosen=[]
 for new,old,start,end,ids,obs in ranges:
  found=next(v for v in a['items'] if v['shot']==old);pts=[t for t in found['pts'] if start<=t<end]
  assert 0<=pts[0]-start<17 and 0<end-pts[-1]<=17
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  chosen.append(dict(shot=new,sourceShot=old,ms=[start,end],pts=pts,cues=ids,square=found['square'],inspect=[pts[j] for j in (0,4,len(pts)//4,len(pts)//2,len(pts)*3//4,len(pts)-5,len(pts)-1)],observation=obs))
 job=dict(n=20,source=sha(video),draft=sha(base),tool=sha(Path(__file__)),selection=sha(w),timebase='1/1000',items=chosen)
 pin=hashlib.sha256(json.dumps(job,sort_keys=True).encode()).hexdigest()[:15]
 out=Q/'020'/('framing-'+pin+'.json');sheet=out.with_suffix('.jpg')
 if not out.exists():
  with reserve('020-check-cuts'):
   assert not sheet.exists()
   panel=Image.new('RGB',(7*184,4*210),'#101725')
   with av.open(str(video))as f:
    s=f.streams.video[0];s.thread_count=2;assert s.time_base==Fraction(1,1000)
    for i,cut in enumerate(chosen):
     f.seek(cut['pts'][0],stream=s,backward=True)
     targets=set(cut['inspect']);x,y,z=cut['square'];j=0
     for fr in f.decode(s):
      if fr.pts not in targets:continue
      a=j*184;b=i*210
      panel.paste(fr.to_image().crop((x,y,x+z,y+z)).resize((182,182),Image.Resampling.LANCZOS),(a,b))
      ImageDraw.Draw(panel).text((a+4,b+184),cut['shot']+' '+str(fr.pts));j+=1
      if j==7:break
     assert j==7
   panel.save(sheet,quality=95)
   store(out,dict(**job,sheet=sha(sheet)))
 assert read(out)==dict(**job,sheet=sha(sheet))
 p.update(previousDraft=sha(base),gameCandidates={})
 for line in p['lines']:
  i=line['id']
  if i in cues:line['ko'],line['en']=cues[i]
  if i==36:line['shot']='D5'
 for cut in chosen:
  for j in cut['cues']:p['lines'][j-1]['shot']=cut['shot']
  p['gameCandidates'][cut['shot']]=dict(cues=cut['cues'],observed=[cut['observation']],type='gameplay',sourceId=m['id'],sourceSha=m['sha256'],testShot=cut['shot'],rangeMs=cut['ms'],crop=cut['square'],frameCount=len(cut['pts']),evidence=sha(out))
 p['experiments'][-1]['cues'].append(36)
 p['refmap']['A09'][0]='0–6 발밑의 햇빛과 그늘에서 먼 건물로 → G1. 등대 불빛과 도시의 평행광은 D1에서 D2로 갈 때 구분한다.'
 p['refmap']['A09'][-1]='74–끝 가까운 곳은 자주 계산하고 먼 곳은 저장값을 사용 → D5와 G4를 연결한다.'
 assert len(check(20,p,inventory()))==5
 target=P/'drafts/020-framing.json';store(target,p)
 print(out,sha(out),sha(target))
if __name__=='__main__':run()
