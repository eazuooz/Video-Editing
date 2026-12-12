from edit import *
from film import ease,cat
def sequence(info):
 with av.open(str(G/info['name'])) as f:
  v=f.streams.video[0];v.thread_count=3
  assert (v.width,v.height)==(1920,1080)
  at=info['inTime'];f.seek(int(at/float(v.time_base)),stream=v)
  it=f.decode(v);item=None;nxt=next(it);last=None
  for j in range(info['count']):
   t=at+j/60
   while nxt is not None and nxt.time<=t+1e-7:
    item=nxt;nxt=next(it,None)
   if item is None and nxt.time-t<.035:item=nxt
   assert item is not None and abs(item.time-t)<.09,(info['src'],t,item.time if item else None)
   if item.pts!=last:
    if info['src'] in ('05c_5','12b_0'):
     w=1080 if info['src']=='05c_5' else 1360
     pix=item.to_ndarray(format='rgb24')[:,960-w//2:960+w//2]
     pic=np.asarray(Image.fromarray(pix).resize((836,836) if w==1080 else (984,782),Image.Resampling.BILINEAR))
    else:pic=item.reformat(width=984,height=554,format='rgb24').to_ndarray()
    last=item.pts
   yield pic
guide={
'01':['바람은 넓게, 발자국은 좁게','말이 지나가도 땅은 제자리','가까운 풀만 골라내기'],
'02':['발판 끝을 떠나는 한 걸음','눈에 보이는 건 점프의 결과','늦게 누르기와 미리 누르기'],
'03':['바닥의 밝고 어두운 경계','만화처럼 보이는 넓은 색면','어두운 쪽에 남는 선'],
'04':['화면 앞으로 들어오는 지붕','인물을 가리는 지붕의 면','인물이 보이면 출구도 보일까?'],
'05':['빨간 유령의 경로','현재 칸과 앞쪽 칸','파란색은 별도의 상태'],
'06':['내일까지 남겨야 할 정보','밤에 집으로 돌아가는 길','정산 → 저장 안내 → 다음 날'],
'07':['폭포에서 얼마나 멀어졌을까?','두 판 사이에서 바뀌는 기준','떠난 뒤에도 판을 따라갈까?'],
'08':['키보다 높이 솟은 문','기둥 사이로 걸어갈 여유','몸보다 먼저 통과하는 시선'],
'09':['화면과 함께 듣는 자체 연주','두 박마다 연주를 바꿀 기회','끊지 않고 바뀌는 빠르기'],
'10':['카메라 옆으로 스치는 바닥','먼 곳에 모이는 깊이 값','눈금 부족과 같은 위치 구별'],
'11':['멀리 있는 나무가 나타나는 곳','멀어질수록 많이 내리기','지면과 만나는 나무 밑동'],
'12':['탭이 바뀌어도 같은 창','그림은 한 번만 보관','보이는 줄만 다시 그리기']}
@lru_cache(2)
def plate(k,b,name):
 w=984;a=Image.new('RGB',(w,w),'#101d32');d=ImageDraw.Draw(a)
 h=836 if k=='05' else 782 if k=='12' else 554
 y=(984-h)//2
 if h>554:
  txt(d,492,y//2,'게임 화면   ·   '+name,34,mint)
  txt(d,492,984-y//2-4,guide[k][b],34,gold)
 else:
  txt(d,492,58,'게임 화면     0'+str(b+1)+' / 03',30,mint)
  txt(d,492,141,name,52,maxw=895)
  txt(d,492,854,guide[k][b],43,gold,maxw=908)
  for z in range(3):d.rounded_rectangle((372+84*z,931,444+84*z,940),4,fill=mint if z==b else '#445875')
 d.rectangle((0,y-3,983,y-1),fill=mint)
 d.rectangle((0,984-y,983,986-y),fill=mint)
 return np.asarray(a)
def compose(k,i,c,j):
 global it
 im=film.label(k,i).copy()
 if c['kind']=='game':
  if c['offset']==j==0:it=sequence(read(X/f'timeline-{k}.json')['sources'][c['block']])
  a=next(it);h,w=a.shape[:2];x=(984-w)//2;y=(984-h)//2
  b=plate(k,c['block'],c['game']).copy();b[y:y+h,x:x+w]=a
  b[y+h:y+h+5,:round(984*(c['offset']+j+1)/c['span'])]=[237,206,131]
  if c['offset']+j+1==c['span']:it.close()
 else:
  idx=c['old_i']
  b=film.panel(k,idx,dict(c,start=c['originalStart']),j,False)
  if idx in [0,len(episodes[k]['cues'])-1] and j<130:
   e=min(ease(j/12),ease((min(130,c['count'])-j)/12))
   x=788;y=799+round((1-e)*20);p=np.asarray(cat('puzzled' if idx==0 else 'relief'))
   a=p[:,:,3:]*e/255
   b[y:y+159,x:x+159]=(1-a)*b[y:y+159,x:x+159]+a*p[:,:,:3]
 im[396:1380,48:1032]=b
 return im
master.compose=compose
def mixasr():
 target=Q/'mix-asr';chunks=target/'chunks';chunks.mkdir(exist_ok=True,parents=True)
 scenes=[]
 for k in episodes:
  master.ff('-i',A/f'{k}.m4a','-ac','1','-ar','24000','-c:a','pcm_s16le',chunks/f'{k}-scene.wav')
  scenes.append(dict(id=k,lines=[c['ko'] for c in read(X/f'timeline-{k}.json')['cues']]))
 transcribe(target,scenes)
if __name__=='__main__':
 from soundtrack import sound
 if sys.argv[1]=='read':
  with reserve('asr'):mixasr()
 else:
  assert sha(B/'work/capture/trace.csv')==read(H/'capture.json')['trace']
  for k in sys.argv[2:] or episodes:
   if not (X/f'levels-{k}.json').exists():
    prep(k)
    with reserve('mix-'+k):sound(k)
   if sys.argv[1]=='mix':continue
   if not (O/k/'captioned.mp4').exists():
    with reserve('encode-'+k):master.movie(k)
   if not (X/f'qa-{k}.json').exists():
    with reserve('qa-'+k):check.verify(k)
