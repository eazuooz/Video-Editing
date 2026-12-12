from pathlib import Path
import json,csv,re,collections,subprocess,hashlib
p=Path(__file__).parent
w=Path('D:/YamyamProduction/shorts-game-dev-catalog/v1/work')
out=w.parent/'output'
out.mkdir(exist_ok=True)
def load(f):return json.loads(f.read_bytes())
def save(f,v):f.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
channels=['저세상개발자','데브조생','Gamit']
labels=dict(U='UI·편의성',G='그래픽·셰이더',M='움직임·조작감',P='물리·최적화',V='카메라·시야',N='네트워크',W='월드·레벨',I='AI·길찾기',D='기획·게임 규칙',S='게임 사운드')
before={'A05':'cuphead-animation-tick','A20':'control-destruction-pipeline','A21':'interior-mapping-window','A23':'doom-push-forward-healing','A32':'normal-map-illusion','A57':'botw-chemistry-rules','A59':'oot-ninja-show-z-targeting','B06':'sea-of-thieves-water-masking','B35':'factorio-belt-gaps','B40':'spiderman-swing-anchor','B55':'splatoon-surface-ink','B56':'portal-seamless-traversal','B68':'batman-origins-snow-below-camera','B69':'starcraft2-replay-input-resimulation','C04':'viewfinder-mesh-slicing','C11':'starcraft-worker-mineral-walk','C21':'d2r-renderer-logic-separation','C30':'d2-modular-sprite-equipment','C15':'엘든 링 · 화면 공간 데칼'}
done=dict(A64='bhxjE5F793g',A54='qhKAoG-oGlg',A49='57XVZ01p4Zs',A48='E-8pupR-BUM')
first='B01 A52 C01 B07 C08 A26 B61 A18 C09 B05 C54 B30'.split()
notes={
'B01':'발밑 풀이 눕는 장면 → 한 줄기의 복원 → 발자국 지도 → 점프할 때의 차이 → 비용 비교',
'A52':'발판을 떠난 순간 → 늦은 입력 → 착지 전 입력 → 두 허용 구간과 조작감 비교',
'C01':'조명 장면 → 점무늬 확대 → 빛과 점 크기 → 어두운 곳의 빗금 → 완성 화면',
'B07':'벽에서 시야 막힘 → 거리 조정 → 벽 일부를 가리는 처리 → 방법별 화면 비교',
'C08':'잡기 직전 방향 전환 → 상태 전환과 목표 칸 → 추적 재개',
'A26':'저장할 값 묶기 → 파일에 쓰기 → 도중에 끊기는 경우 → 남은 기록 확인',
'B61':'발판만 이동 → 프레임 사이 이동량 → 회전하는 바닥 위 위치 → 결과 대조',
'A18':'유난히 큰 문 → 이동에 쓰는 공간 → 카메라와 통과 여유 → 실제 플레이',
'C09':'소동과 함께 음악 변화 → 짧은 구절로 나누기 → 행동에 맞춘 연결 → 플레이로 복귀',
'B05':'멀리서 깜빡임 → 겹친 표면 → 깊이 정밀도 → 가까운 면과 먼 면 비교',
'C54':'둥근 수평선 → 평면 격자 → 거리에 따라 내려가는 점 → 화면 안팎의 차이',
'B30':'긴 아이템 목록 → 생성 비용 → 보이는 칸만 재사용 → 스크롤 중 갱신'}
sources={}
for ch,chan,count in zip('ABC',channels,[78,95,65]):
 a=load(w/(ch+'.json'));assert len(a)==count
 for i,x in enumerate(a,1):
  k=f'{ch}{i:02}';s=dict(code=k,channel=chan,title=x['title'],url=x['url'])
  assert x['url']=='https://www.youtube.com/shorts/'+x['id']
  if ch!='A' or i<=65:
   m=load(w/(k+'.meta.json'));assert m['id']==x['id'] and (w/(k+'.jpg')).stat().st_size>3000 and (w/m['source']).stat().st_size>0
   s.update(duration=m['duration'],frames=m['samples'],sha256=m['sha256'],media=m['source'])
   assert hashlib.sha256((w/m['source']).read_bytes()).hexdigest()==m['sha256']
   s.update(audio=k+'.m4a',local=k+'.analysis.mp4')
   assert (w/s['local']).stat().st_size>0 and (w/s['audio']).stat().st_size>0 and len(s['frames'])==10
  sources[k]=s
assert len(set(x['url'] for x in sources.values()))==238
exclude='사무용품 가격|기술 출시 연도|일반 개발자 채용|AI 그림 동향|챗봇 뉴스|스키 여행|스노보드 여행|일반 웹 개발|이미지 연구사|통신·깃허브 이슈|개발자 약어|일반 코드 리뷰|챗봇 화법'.split('|')
used=set();rows=[]
for line in (p/'ideas.txt').read_text(encoding='utf8').splitlines():
 m=re.fullmatch(r'((?:[ABC]\d\d )+)([A-Z]) (.+)\|(.+)',line);assert m,line
 ks=m[1].split();k=ks[0];assert not used.intersection(ks);used.update(ks)
 old=before.get(k,'');link=''
 if old and old.isascii():
  folder=Path('projects')/('shorts-'+old);assert folder.is_dir()
  proof=folder/'publishing/youtube-upload.json'
  if proof.exists():
   yt=load(proof).get('videoId')
   if yt:link='https://youtube.com/shorts/'+yt
  if (folder/'project.json').exists():
   old=load(folder/'project.json').get('title') or old
 old={'normal-map-illusion':'법선 텍스처로 벽돌의 깊이 표현','interior-mapping-window':'창문 안 가상 공간과 인테리어 매핑'}.get(old,old)
 if k in done:link='https://youtube.com/shorts/'+done[k];old='2027. 1. '+str(11+list(done).index(k))+'. 오전 7시'
 state='예약 완료' if k in done else '기존작 대조' if k in before else '우선 추천' if k in first else '제작 후보'
 rows.append(dict(code=k,refs=ks,area=labels[m[2]],title=m[3],demo=m[4],status=state,previous=old,link=link,sequence=notes.get(k,'')))
assert len(rows)==208 and len(used)==225 and used=={k for k,v in sources.items() if 'duration' in v}
rows.sort(key=lambda r:(['우선 추천','제작 후보','기존작 대조','예약 완료'].index(r['status']),first.index(r['code']) if r['code'] in first else 99))
for j,reason in enumerate(exclude,66):
 k='A'+str(j);rows.append(dict(code=k,refs=[k],area='기타',title=sources[k]['title'].split('#')[0],demo=reason,status='제외',previous='',link='',sequence=''))
assert len({k for r in rows for k in r['refs']})==238
for i,r in enumerate(rows,1):r['n']=i
data={'sources':sources,'rows':rows,'channels':channels,'asOf':'2026-12-12'}
save(p/'catalog.json',data)
with (out/'목록.csv').open('w',encoding='utf-8-sig',newline='') as f:
 z=csv.writer(f);z.writerow(['순서','구분','분야','얌얌코딩 가제 또는 제외 원제','Unity 실험 또는 제외 사유','관찰한 흐름 요약','기존작 또는 예약','우리 영상','참조 ID','채널','원제','원본 주소','초'])
 for r in rows:
  for key in r['refs']:
   s=sources[key];z.writerow([r['n'],r['status'],r['area'],r['title'],r['demo'],r['sequence'],r['previous'],r['link'],key,s['channel'],s['title'],s['url'],s.get('duration','')])
page=(p/'page.html').read_text('utf8').replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
(out/'index.html').write_text(page,'utf8')
print(collections.Counter(r['status'] for r in rows),sum('audio' in s for s in sources.values()))
