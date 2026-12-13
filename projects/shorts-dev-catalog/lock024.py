"""Bind 024 narration to checked captures, the replay's actual PTS and the original sequence."""
from world024 import *
import narrate

edits={
 1:('마인크래프트에서 물가 오른쪽 언덕을 보세요.', 'Look at the hill to the right of the water in Minecraft.'),
 2:('저 밑에 동굴이 있을까요? 산 높이만 보고도 맞힐 수 있을까요?', 'Is there a cave underneath? Could you tell just from the height of the hill?'),
 3:('먼저 땅을 위에서 볼게요. 예전 자바 에디션의 해안선을 간단히 만들어 보죠.', 'Let’s look down and model how an older version of Java Edition shaped a coastline.'),
 5:('네모를 잘게 나눠도, 바깥 모양은 여전히 네모죠?', 'Divide the square into smaller tiles. Is the outline still square?'),
 6:('왼쪽 물가에서 땅 한 칸을 빼 볼게요. 바닷물이 안으로 들어오죠?', 'Remove one tile on the left. See the sea reach inland?'),
 7:('오른쪽엔 한 칸을 더했어요. 이번엔 땅이 바다로 튀어나옵니다.', 'Add a tile on the right. Now the land juts out into the sea.'),
 8:('이걸 더 작은 칸으로 반복하면 만과 곶이 생겨요.', 'Repeat with smaller tiles to form bays and headlands.'),
 9:('그런데 사막 바로 옆에 눈밭이 붙으니 좀 이상하죠?', 'Doesn’t snow right next to a desert look odd?'),
 10:('그래서 기온 차가 너무 큰 경계엔 중간 기후를 끼워 넣었어요.', 'An intermediate climate eased the sharpest temperature changes.'),
 11:('이번엔 기온이 같은 두 곳을 골라서 습도만 바꿔 볼게요.', 'Now take two places at the same temperature and change only the humidity.'),
 12:('건조한 왼쪽엔 선인장이, 습한 오른쪽엔 숲이 어울리죠.', 'A cactus fits the dry left side, and a forest fits the wetter right.'),
 13:('바닷가엔 모래를 두고, 섬 안쪽에서 바다까지 강도 그려 볼게요.', 'Add sand along the shore and draw a river from inland to the sea.'),
 14:('그런데 숲을 정하면 땅의 높이까지 정해질까요?', 'But does choosing a forest also determine how high the land will be?'),
 15:('저 나무 밑을 보세요. 숲이 비탈을 따라 올라가죠?', 'Look below those trees. See how the forest climbs the hillside?'),
 16:('동굴과 절벽 업데이트에선 지형이 숲과 따로 달라질 수 있어요.', 'In the Caves and Cliffs update, the terrain can vary independently of the forest.'),
 17:('어떻게 그럴까요? 큰 굴곡만 그리면 이렇게 매끈한 산이 나와요.', 'How? Start with a single broad rise. The mountain looks smooth.'),
 18:('여기에 작은 골을 더하고, 더 촘촘한 굴곡을 한 번 더 얹어요.', 'Add smaller dips, then layer finer bumps on top.'),
 19:('멀리서는 산 하나인데, 가까이 가면 울퉁불퉁하죠?', 'It looks like one mountain from afar. See those bumps up close?'),
 20:('이렇게 크기가 다른 불규칙한 무늬를 겹치는 걸 프랙탈 노이즈라고 불러요.', 'Layering irregular patterns at different scales like this is called fractal noise.'),
 21:('같은 자리에 나무를 심었어요. 왼쪽 굴곡만 줄이니 같은 숲이 평지와 산으로 갈리죠?', 'The trees have the same layout. Flatten the ground on the left and the same forest covers a plain or a mountain.'),
 22:('높이 지도에서 이 점을 찍으면, 여기 땅 표면의 높이 하나만 나와요.', 'A height map gives just one surface height at this spot.'),
 23:('그런데 산 밑을 뚫어도 위에 찍은 점은 그대로예요.', 'Hollow out the mountain. The point on top stays put.'),
 24:('그럼 동굴 천장과 바닥은 어떻게 구별할까요?', 'So how do we tell the cave ceiling from its floor?'),
 25:('오른쪽으로 튀어나온 바위를 보세요. 위에서 안 보이는 곳을 옆에서 잘라 볼게요.', 'See that rock jutting out to the right? A cross section can reveal what the overhead view hides.'),
 26:('이번엔 땅속에서도 높이마다 값을 확인해요. 이 값을 밀도라고 불러요.', 'Now sample a value at different heights underground. That value is called density.'),
 27:('이 모형에선 빨간 곳을 돌로 채우고, 파란 곳은 비웁니다.', 'In this model we fill the red region with rock and leave the blue one empty.'),
 28:('아래로 내려가 보죠. 돌이 끝나는 곳이 천장이고, 다시 시작하는 곳이 바닥이에요.', 'Trace the line down. Rock ends at the ceiling and begins again at the floor.'),
 29:('물 높이도 지역마다 달라요. 왼쪽은 물이 고였지만 오른쪽 통로는 더 낮아도 말라 있죠.', 'Water levels vary locally too. Water pools on the left, yet even lower down the right passage stays dry.'),
 30:('왼쪽처럼 큼직한 공간은 치즈에 난 구멍을 닮아서 치즈 동굴이라고 해요.', 'Wide chambers like the one on the left resemble holes in cheese. These are called cheese caves.'),
 31:('오른쪽처럼 길게 구불거리면 스파게티 동굴이고요.', 'A winding tunnel like the one on the right is a spaghetti cave.'),
 32:('또 점적석 동굴에선 바닥에 뾰족한 석순도 볼 수 있어요.', 'In dripstone caves you can also see pointed stalagmites on the floor.'),
 33:('자, 위에 찍은 점은 하난데 그 아래엔 천장과 바닥이 따로 있죠?', 'One point marks the surface, but below it we found both a ceiling and a floor.'),
 34:('그래서 저 산도 높이만 봐서는 몰라요. 속이 비었는지는 그 아래까지 살펴봐야 하죠.', 'That’s why the mountain’s height alone can’t tell us about a cave. We need to look beneath it.')
}
observations=[
 '고정한 주황색 배를 남겨 두고 왼쪽 한 칸을 바다로, 오른쪽 한 칸을 땅으로 바꿨다. 가장자리에만 변화를 반복했다.',
 '같은 기온인 두 자리의 습도는 0.2368과 0.7632다. 선인장과 숲을 가까이 보고 다시 넓혀 강이 해안에 닿는지 확인했다.',
 '같은 능선에 작은 골과 촘촘한 굴곡을 차례로 더했다. 가는 점선은 처음의 높이다. 확대할 때는 작은 골이 화면 안에 들어온다.',
 '0.18배와 1배 지형은 같은 28도 카메라와 나무 배치를 공유한다. 아래만 비워도 지표 표식은 같은 픽셀에 있다.',
 '한 줄의 지표, 천장, 바닥과 양쪽의 다른 수위를 확인했다. 석순은 별도 예시로만 보여 준다.']
def verified():
 f=base/'world024-94de8394d8cce92f.json'
 assert sha(f)=='fb0b1828c94fa8dbf089c878afbd390e40500c0bc8edb683fd2e69c9851061fe'
 v=read(f);pin=v['inputs'];folder=Path(v['capture'])
 assert setup(shots())[0]==pin and sha(editor/name)==pin['source']
 assert sha(f.with_suffix('.png'))==v['sheetSha'] and len(v['frames'])==24
 assert all(sha(folder/n)==h for n,h in v['frames'].items())
 assert v['sectionIdentical']==[0,2,7,10] and v['boatBox']==[96,73,164,325]
 assert sha(base/'world024-4892731e3401f320.json')=='babfac955aa1958ce33619fab8dcdad3e51b9d14d2b82f213dbad05612cd0fa1'
 assert sha(P/'world024.py')=='c463657b6cb1b34f95c34469eb51bbd206d211b42bb69854bc8b0d364b845262'
 return f,v
def lock():
 f,r=verified()
 p=read(draft);original=P/'drafts/024-preflight.json';plan=P/'plans/024.json'
 assert sha(P/'trials/024-framing.json')=='73398eb675842f15d6097292c7098840e2ce075472edc541584718a7f8a6cce6'
 framing=read(P/'trials/024-framing.json')
 w=read(base/framing['receipt'])
 assert sha(base/framing['receipt'])==framing['sha256'] and w['scale']=='1/15360'
 assert sha((base/framing['receipt']).with_suffix('.jpg'))==w['photo']==framing['photo']
 assert sha(draft)==framing['draftSha']
 g=read(P/'trials/024-game.json');data=read(P/'trials/024-input.json')
 assert sha(P/'trials/024-input.json')==g['input']
 assert sha(P/'trials/024-reference-listening.json')==data['sourceReview']
 assert len(read(P/'trials/024-reference-listening.json')['order'])==len(p['refmap']['A13'])==9
 ref=read(base/'reference-survey.json')['A13']
 assert all(ref[k]==v for k,v in data['reference'].items()) and len(ref['times'])==64
 assert ref['sheet']==sha(base/'ref-A13-64.jpg')
 assert w['header']['plan']==p['previousDraft']==data['planSha']
 meta=read(D/'game'/p['clip']/'evidence.json')
 assert meta==g['gameCandidate']==data['gameCandidate']
 assert meta['author']=='Replay Library' and meta['license']=='Creative Commons Attribution license (reuse allowed)'
 assert sha(D/'game'/p['clip']/meta['name'])==meta['sha256']==w['header']['video']
 if not original.exists():
  assert sha(plan)==p['previousDraft']
  with original.open('xb')as fp:fp.write(plan.read_bytes())
 assert sha(original)==p['previousDraft']
 p.update(status='locked',gameShots={},priorPlanSha=sha(draft),title='마인크래프트에서 산 높이만 보면 동굴을 찾을 수 없는 이유')
 for key,c in p['gameCandidates'].items():
  item=next(t for t in w['items'] if t['shot']==c['testShot'])
  start,end=c['rangeMs'];assert [start,end]==item['rangeMs'] and item['square']==c['crop']
  pts=item['pts']
  assert len(set(pts))==len(pts)==c['frameCount'] and all(y-x==256 for x,y in zip(pts,pts[1:]))
  assert start*15360<=pts[0]*1000<pts[-1]*1000<end*15360
  assert c['sourceSha']==meta['sha256'] and c['sourceId']==meta['id']
  p['gameShots'][key]=dict(clip=c['sourceId'],sha256=c['sourceSha'],start=start/1000,end=end/1000,
    crop=c['crop'],ptsSha=framing['sha256'],kind=c['type'],observation=c['observed'][0],localScopeChecked=True,publicApproved=False)
 for i,(ko,en) in edits.items():
  assert p['lines'][i-1]['id']==i
  p['lines'][i-1].update(ko=ko,en=en)
 p['notes'][-1]='Replay Library · Zyphon의 실제 지상 리플레이 네 구간을 무음으로 사용한다. 원래 시각을 유지한다. G4의 원본에는 잠깐 같은 화면이 이어진다. 지하 공간과 식생은 별도 Unity 모형에서 설명한다.'
 p['notes']+=['22번은 선택한 한 지점의 지표 높이만 뜻한다. 동굴 바닥과 천장은 그 아래에 있다. 물 높이는 지역에 따라 다르다. 32번의 점적석은 별도 예시다.',
  '기후 비교에서 선인장과 나무는 기온이 같은 두 칸에 둔다. 실제 게임이 습도만으로 숲과 사막을 정한다고 단정하지 않는다. 실험의 지형 크기와 색은 자체 표현이다.']
 proof={};cap=dict(path=f.name,sha256=sha(f))
 for exp,obs in zip(p['experiments'],observations,strict=True):
  exp.update(pilot=obs,engineVersion=r['inputs']['engine']['version'],recording='CatalogWorld024.World · 1080×1080 · 60 fps',settings='16 → 1,072 land tiles · surface and section in model coordinates')
  proof[exp['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
 check(24,p,inventory())
 assert sha(plan)==p['previousDraft'] or read(plan)==p
 if read(plan)!=p:store(plan,p)
 rec=dict(planSha=sha(plan),originalPilotPlan=sha(draft),experiments=proof)
 if not (base/'pilot.json').exists():store(base/'pilot.json',rec)
 assert read(base/'pilot.json')==rec
 _,verifiedSha=narrate.locked(24)
 doc=dict(n=24,plan=sha(draft),lockedPlan=verifiedSha,proof=f.name,sha256=sha(f),pilotSha=sha(base/'pilot.json'),runner=sha(P/'world024.py'),observations=observations,
  samples={'0002.png':'땅 한 칸 빼기','0006.png':'해안선','0022.png':'기온이 같은 두 자리','0015.png':'같은 산 확대','0019.png':'단면 세 지점','0020.png':'물 높이 비교','0021.png':'석순'},
  extra=[dict(path=f.with_suffix('.png').name,sha256=r['sheetSha'],title='Unity 시험 24장'),dict(path='windows-bd9991f50754846f.jpg',sha256=framing['photo'],title='실제 게임 네 구간')],
  observation='시험 첫 판에서 배 끝이 잘리고 옅은 고리가 겹쳐 보였다. 배의 크기와 고리의 깊이를 고치고 두 기후를 가까이서 비교했다. 22번째 발화는 산의 최고점과 선택한 지표점이 다르므로 표현을 바꿨다.',
  remaining='대사별 청취와 본촬영, 자막·혼합음·완성본 검수가 남았다. 23번 표본은 해안과 배가 잘리므로 강은 11번의 넓은 구도를 사용한다.',
  locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
 if not (P/'trials/024.json').exists():store(P/'trials/024.json',doc)
 assert read(P/'trials/024.json')==doc
 print(verifiedSha)
if __name__=='__main__':lock()
