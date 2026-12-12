from prep import *
from audio3 import sound
from functools import lru_cache
render.guide['09'][2]='거위의 행동에 맞춘 연주'
render.guide['02'][2]='착지 직전의 점프 입력'
render.guide['04'][1]='인물과 길을 한눈에 보려면?'
render.guide['10'][1]='깊이 눈금    가까이 1   →   멀리 0'
# Short labels follow the demonstration instead of covering the active area.
keys=[
 ['끝의 위치 + 속도','휘는 만큼 복원','땅에 남는 색','뿌리에서 읽기','높이 정보 없음','높이도 저장','줄기별 계산        공유 지도'],
 ['위  엄격한 판정    /    아래  유예','예시   60 fps  ×  0.1초  =  6프레임','입력 보관  →  착지  →  점프','동작 1  →  동작 2  →  동작 3'],
 ['하프톤','고정된 점','조명에 맞춘 점','일반 조명','어두운 쪽에 해칭','일반 조명','코믹 셰이더'],
 ['카메라 거리 조절','가려진 인물 표시','물체 단위로 투명화','시선 부근만 제거'],
 ['추격  →  흩어짐','분홍   ↖                ↗   빨강','점 회수  →  추격 재개'],
 ['기록에서 작물 복원','정적 램(SRAM) + 배터리','0 1 1 0 1 1 0 1    =    1바이트','왼쪽   이전 기록    /    오른쪽   쓰는 중','완료한 기록으로 복귀','저장할 시점 선택','자동 저장'],
 ['발의 좌표가 고정','매 프레임 발밑 확인  →  이동량 전달','중심에서 발까지','수평 속도 없음','수평 속도 유지'],
 ['너비가 부족할 때','충돌 범위 확인','카메라가 지날 높이','시야각과 공간','폭과 단 높이','의자와 사람의 비율'],
 ['상황 실험 · 열쇠','차분한 두 박','다급한 두 박','두 박씩 나누기','다음 구절에서 전환','두 박 쉬기','다시 차분하게','음악에 맞춘 편집','행동에 맞춘 연주'],
 ['두 면이 거의 같은 거리','가까이 0   →   멀리 1','두 깊이 값이 같은 칸에 저장','가까이 1   →   멀리 0','깊이 값만 조정'],
 ['배치는 평면','밝은 곳에서 어두운 곳으로','1 × 1 = 1','2 × 2 = 4','3 × 3 = 9','집과 나무에도 적용','굽힘  →  0','이동하면서 다시 계산'],
 ['7 × 5  =  35칸','번호           수량           위치','다음 줄의 첫 번호  +7','여분 7칸 추가','빠져나간 줄을 재사용','빈칸은 건너뛰기']]
@lru_cache(maxsize=32)
def badge(title):
 im=Image.new('RGB',(984,82),'#101d32');d=ImageDraw.Draw(im)
 txt(d,117,41,'Unity 3D',32,mint,maxw=174);d.rectangle((220,20,223,62),fill='#486178')
 txt(d,607,41,title,36,gold,maxw=726)
 return np.asarray(im)
def compose(k,i,c,j):
 if c['kind']=='game':return render.compose(k,i,c,j)
 im=film.label(k,i).copy()
 with Image.open(W/'capture'/f"{int(k)}-{c['start']+j:05d}.jpg") as pic:
  b=np.array(pic.resize((984,984),Image.Resampling.BILINEAR))
 si=int(c['stage']);j1=c['ordinal'];tag=keys[int(k)-1][si-1]
 if k=='08' and si==1 and j1==2:tag='조이스틱으로 방향 조절'
 if k=='06' and si==3 and j1==2:tag='500비트  →  63바이트'
 if k=='06' and si==4 and j1<2:tag='루비   ·   128 KB'
 if k=='01' and si==7 and j1>=2:tag='참고 실험  ·  메모리와 GPU 부담 감소'
 if k=='12' and si==3:tag='첫 번째 칸의 순번   '+str(1+7*int((c['offset']+j)/60/1.52))
 if k=='04' and si==2 and j1==0:tag='인물이 가려진 상태'
 if k=='07' and si==3 and j1==0:tag='회전량을 빼먹으면'
 if k=='11' and si==6 and j1==0:tag='땅에만 적용'
 b[:82]=badge(tag)
 if k=='09':
  fast=si in [3,5,9];ticks=8 if fast else 4;step=(j%60)*ticks//60
  b[909:984]=[16,29,50]
  for g in range(ticks):
   a=170+644*g//ticks
   b[928:965,a:a+644//ticks-9]=([237,206,131] if fast else [121,227,206]) if step==g and (si!=6 or j<c["count"]-60) else [54,74,99]
 if si==1 and j1==0 and j<103 and k!='09':
  a=min(film.ease(j/12),film.ease((min(103,c['count'])-j)/12))
  icon=np.asarray(film.cat('puzzled'));alpha=icon[:,:,3:]*a/255
  b[800:959,798:957]=(1-alpha)*b[800:959,798:957]+alpha*icon[:,:,:3]
 im[396:1380,48:1032]=b
 return im
master.compose=compose
def assemble(k):
 if not (Z/f'levels-{k}.json').exists():
  with reserve('mix-'+k):sound(k)
 if not (O/k/'captioned.mp4').exists():
  with reserve('encode-'+k):master.movie(k)
 if not (Z/f'qa-{k}.json').exists():
  with reserve('qa-'+k):check.verify(k)
def listen():
 target=Q/'mix-asr';chunks=target/'chunks';chunks.mkdir(exist_ok=True,parents=True)
 scenes=[]
 with reserve('asr'):
  for k in book:
   master.ff('-i',O/k/'captioned.mp4','-vn','-ac','1','-ar','24000','-c:a','pcm_s16le',chunks/f'{k}-scene.wav')
   scenes.append(dict(id=k,lines=[c['ko'] for c in read(Z/f'timeline-{k}.json')['cues']]))
  transcribe(target,scenes)
if __name__=='__main__':
 if sys.argv[1]=='finish':
  from shoot import shoot
  shoot('capture',False)
 if sys.argv[1]!='asr':
  proof=read(Z/'capture.json')
  assert sha(W/'capture/trace.csv')==proof['trace']
  assert proof['job']['shots']==list(shots())
  for k in sys.argv[2:] or book:assemble(k)
 if sys.argv[1]!='one':listen()
