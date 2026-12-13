"""Store proposed dialogue changes after viewing the two independent clips, without locking the engine pilots."""
from decisions import *
from fractions import Fraction
from reframe022_023 import revisions
verified={22:('reframe-d08a89464d06f56d','38fb355cd3cd9eeff8b219724535daef6f0ade8dc94ffd1b0e1dad347eca24be','footage-f81d547ff9c37712'),
23:('reframe-a1e233632434f159','c94765939d44b5ecee8914548a4e3221e5389fe7f20d9e6e331aa70a1417fe6a','footage-a64de00c835d3763')}
select={
 22:[
 ('G1','G1',77400,87900,'노란 사각형 옆에서 인물이 철광석을 직접 캔다. 한 개씩 늘어나는 획득 표시를 본 뒤 인물 쪽으로 시선을 돌린다.'),
 ('G2','G2',478550,481700,'연료 없음에서 석탄 아이콘이 생기고 진행 막대가 초록색으로 찬다. 오른쪽 팝업이 들어오기 전에 끊는다.'),
 ('G3','G3',504900,514950,'채굴기가 왼쪽에 있고 광석이 나오는 자리가 위에 표시된다. 용광로는 오른쪽에 따로 떨어져 있다. 두 기계를 연결한 장면으로 설명하지 않는다.'),
 ('G4','G4a',551100,557960,'출력 방향 위에 놓을 상자 위치를 고른다. 초록색 미리 보기와 갈색 상자의 변화를 시간 순으로 표시한다.'),
 ('G5','G4b',559000,571000,'상자 왼쪽 아래 첫 칸에 철광석이 쌓인다. 숫자가 1에서 2로 바뀌는 실제 위치만 짚는다. 아이템을 꺼내는 571초대는 제외한다.')],
 23:[
 ('G1','G1',93600,104500,'붉은 차는 대체로 화면 아래 중앙에 남는다. 흙길의 흰 경계와 길가 표지가 먼저 스친다.'),
 ('G2','G2b',149800,157900,'150초대 옅은 길 왼쪽의 벽이 빠르게 지나가고 앞쪽 경사로가 커진다. 카메라의 내부 수치나 차량의 등속 여부는 추정하지 않는다.'),
 ('G3','G3',194300,198800,'빨강과 흰색이 번갈아 나오는 연석이 굽은 길을 따라 화면 양쪽으로 바뀐다. 같은 무늬를 직접 만든 길에 옮겨 실험한다.'),
 ('G4','G4',226300,235000,'뒤쪽에 숫자가 보이는 차를 잠깐 보고, 길 양옆의 연석과 화살표로 눈을 옮긴다. 차의 위치와 길의 변화가 다르다.')]}
lines={
 22:{
 12:('석탄을 넣자 채굴기가 돌아가죠?','Add coal and the drill starts running.'),
 17:('다시 팩토리오를 볼게요. 오른쪽 용광로가 채굴기와 떨어져 있죠?','Back in Factorio, see the gap between the drill and the furnace on the right?'),
 18:('광석을 주우러 오지 않으려면, 나오는 자리에 뭘 놓으면 될까요?','What could you put at the outlet so you don’t have to pick up the ore?'),
 33:('여기서는 광석이 나오는 자리에 상자를 놓았어요.','Here the player puts a chest right at the outlet.'),
 34:('손을 떼도 광석이 쌓이죠? 이제 다음에 뭘 연결할지 생각할 여유가 생겨요.','The ore piles up on its own. Now you have time to plan the next connection.')},
 23:{
 1:('트랙매니아에서 빨간 차를 보세요. 화면 아래쪽에 머물러 있죠?','Watch the red car in Trackmania. It stays near the bottom of the screen.'),
 12:('다시 게임을 볼게요. 왼쪽 벽과 멀리 있는 길을 보세요.','Back in the game, look at the wall on the left and the road in the distance.'),
 23:('길가의 빨갛고 하얀 줄무늬를 보세요.','Look at the red and white stripes along the edge.'),
 35:('차 뒤의 숫자를 읽지 않아도, 길이 얼마나 빨리 스치는지 보이죠?','Even without reading the numbers on the car, can you see how fast the road slips by?')}}
excluded={
 22:['실제 시료에서 용광로가 배출구에 붙지 않는다. 가공 장치에 바로 넣는 경우는 Unity의 돌 실험에서만 보여 준다.','첫 구도는 연료 설명창과 용광로가 잘렸다. 채굴기 상태 창과 상자 배치 구도를 넓히고 메뉴가 열리는 부분을 뺐다.','상자 수량은 원본 속 아이템을 꺼내기 전까지 관찰한다. 동작이 적은 메뉴의 동일 프레임을 건너뛰거나 늘리지 않는다.'],
 23:['019에서 사용한 51.5초까지는 제외했다. 148초의 검은 전환, 166초 이후 고정 카메라와 225초의 점프는 이 비교에서 쓰지 않는다.','G2a에서는 가까운 나무가 잘 보였지만 벽 비교에는 G2b가 맞는다.','첫 구도의 왼쪽 위에 잘린 시간이 나타났다. 정사각형을 아래로 내려 계기와 바퀴를 함께 둔다.']}
def keep(path,value):
 if not path.exists():store(path,value)
 assert read(path)==value
def make(n):
 folder=Q/f'{n:03}';tag,pin,scan=verified[n]
 f=folder/(tag+'.json');receipt=read(f)
 assert sha(f)==pin and receipt['photo']==sha(f.with_suffix('.jpg'))
 assert receipt['config']['driver']==sha(P/'reframe022_023.py')
 first,h,_=revisions[n]
 raw=folder/(first+'.json')
 assert sha(raw)==h==receipt['config']['initial'] and sha(raw.with_suffix('.jpg'))==read(raw)['photo']
 base=folder/(scan+'.json');g=read(base);head=g['header']
 assert sha(base)==receipt['config']['survey'] and head==receipt['config']['header']
 assert all(sha(folder/k)==v for k,v in g['sheets'].items())
 assert sha(P/'scan022_023.py')==head['driver']
 assert sha(folder/'reference-survey.json')==head['referenceSurvey']
 assert sha(P/f'trials/{n:03}-input.json')==head['input']
 notes=P/f'trials/{n:03}-source-notes.json'
 assert read(notes)['survey']==head['referenceSurvey'] and read(notes)['input']==head['input']
 src=planpath(n)
 if sha(src)!=head['script']:src=P/f'drafts/{n:03}-preflight.json'
 assert sha(src)==head['script']
 d=read(src);d.update(previousDraft=sha(src),gameCandidates={})
 media=D/'game'/d['clip'];meta=media/'evidence.json';m=read(meta)
 assert sha(meta)==head['metadata'] and sha(media/m['name'])==head['source']==m['sha256']
 assert not m['publicUseConfirmed'] and m['license'].startswith('Creative Commons Attribution')
 for i,(ko,en) in lines[n].items():
  z=d['lines'][i-1];assert z['id']==i and z['shot'].startswith('G')
  z.update(ko=ko,en=en)
 if n==22:
  d['lines'][33]['shot']='G5'
  d['notes'][0]='수작업, 연료 공급, 실제로 떨어진 두 기계와 출력 방향, 상자 배치와 수량으로 이어진다. 연료와 빈 공간이 있는 상태에서의 예다.'
  d['refmap']['A11'][-1]='64.54–끝 다음 반복에서 달라지는 조작 → G4에서 상자를 놓고 G5에서 철광석이 늘어나는 순간을 본다.'
  assert sha(folder/'details-478-559.jpg')=='6e8b6811bc9348992dd5460ca3ff8797253052ca7f311733f000946d0761ddde'
 else:
  d['notes'].append('뒤쪽에 숫자가 보인다. 차를 먼저 짚고 길 가장자리로 시선을 옮기며 게임 안에서 속도를 바꿨다고 설명하지 않는다.')
 results=[]
 for shot,trial,a,b,detail in select[n]:
  item=next(z for z in receipt['items'] if z['shot']==trial)
  assert item['rangeMs'][0]<=a<b<=item['rangeMs'][1]
  pts=[t for t in item['pts'] if a<=t*Fraction(receipt['scale'])*1000<b]
  ids=[k['id'] for k in d['lines'] if k['shot']==shot]
  assert pts and ids and all(q<p for q,p in zip(pts,pts[1:]))
  d['gameCandidates'][shot]=dict(cues=ids,observed=[detail],type='gameplay',sourceId=m['id'],sourceSha=m['sha256'],testShot=trial,rangeMs=[a,b],crop=item['square'],frameCount=len(pts),evidence=pin)
  results.append(dict(shot=shot,frameCount=len(pts),observation=detail,firstPts=pts[0],lastPts=pts[-1]))
 assert all(v['lastPts']<w['firstPts'] for v,w in zip(results,results[1:]))
 assert all(k['inputsFound'] for k in check(n,d,inventory()))
 assert {k['shot'] for k in d['lines'] if k['shot'].startswith('G')}==set(d['gameCandidates'])
 path=P/f'drafts/{n:03}-framing.json';keep(path,d)
 keep(P/f'trials/{n:03}-game.json',dict(gameCandidate=m,raw=sha(meta),planSha=sha(src),reference=head['referenceSurvey'],input=head['input'],notes=sha(notes),driver=sha(Path(__file__)),surveys=[dict(path=r.name,sha256=sha(r),sheet=sha(r.with_suffix('.jpg'))) for r in (raw,f)],scan=dict(path=base.name,sha256=sha(base),frames=sum(len(w['pts'])for w in g['windows']),samples=sum(len(w['samples'])for w in g['windows'])),observed=results,constraints=excluded[n],locked=False,publicApproved=False))
 record=dict(n=n,driver=receipt['config']['driver'],receipt=f.name,sha256=pin,photo=receipt['photo'],candidate=path.relative_to(P).as_posix(),draftSha=sha(path),scale=receipt['scale'],tested=sum(len(x['pts'])for x in receipt['items']),adjacentDuplicates=sum(x['adjacentEqual']for x in receipt['items']),selected=results,reject=excluded[n],nextStep='엔진에서 가장 까다로운 장면을 먼저 시험하고 실제 대사 길이와 원본 프레임을 맞춘다.',gameLocked=False,humanApproved=False,realTimePlayback=False)
 keep(P/f'trials/{n:03}-framing.json',record)
 print(n,sha(path),record['tested'],[(z['shot'],z['frameCount']) for z in results])
if __name__=='__main__':
 for n in (22,23):make(n)
