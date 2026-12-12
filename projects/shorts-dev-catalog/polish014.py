"""Second cut after the A02 comparison. Keep audio, voice, camera, timing and original cut immutable."""
import edit014 as e
import verify014 as v
from series import *
from PIL import Image
from PIL import ImageDraw
from grid014 import tag,arrow,line,mint,gold,red,navy,white
import math
assert sha(P/'edit014.py')=='1c8aefa300f12c367255d4455935c2bf1cd317ab05a1867b03acf0766a8bf466' and sha(P/'grid014.py')=='d16132c3b7d49d6fa3e926aeb0d04ff273a41b5ccf3a693c4a9c8b239a8dba14'
baseqa=e.qa
assert sha(baseqa/'validation.json')=='acd8d36d4ebee6ddce167488c23e823a18d6b7d0bdc3352d8e96eae17a36274b'
first=read(baseqa/'validation.json');original=e.dest
assert all(sha(original/f)==h for f,h in first['files'].items())
version=sha(Path(__file__))[:16]
qa=e.qa=v.qa=e.b/('polish-'+version)
dest=e.dest=v.dest=W/('polish014-'+version)
e.badges.update({6:'한 칸씩 처리할 때',7:'한 칸의 계산법을 정한 다음',8:'그래픽 카드가 여러 칸에 나눠 적용',9:'옆 칸도 지금 계산하고 있다면?',10:'먼저 그려 둔 그림은 읽을 수 있다',11:'이 프로그램 이름이 픽셀 셰이더',15:'원본의 오른쪽 두 칸에서 색 읽기',16:'새 그림에서는 두 칸 왼쪽에 표시'})
basegrid=e.grid
def revised(im,i,j,n):
 b=basegrid(im,i,j,n)
 if i not in (6,7,8,9,10,11):return b
 d=ImageDraw.Draw(b)
 if i==9:
  # Zoom in on the two actual output cells. The second one is still pending.
  d.rectangle((0,364,901,887),fill=navy)
  tag(d,450,408,'옆 칸의 답을 쓸 수 있을까?',39,white)
  phase=(math.sin(j/10)+1)*.5
  for x,c in [(225,mint),(488,red)]:
   d.rounded_rectangle((x,513,x+186,695),15,fill='#1f324a',outline=c,width=6)
  tag(d,318,598,'내 칸',40,mint)
  tag(d,581,586,'옆 칸',40,red)
  for k in range(3):
   a=552+k*29
   d.ellipse((a-8,641,a+8,657),fill=red if (j//12)%3==k else '#754e5c')
  tag(d,318,759,'계산 중',35,mint);tag(d,581,759,'아직 모름',35,red)
  if j>=150:
   arrow(d,(553,807),(347,807),red)
   size=round(23+phase*6)
   for f in (1,-1):line(d,(450-size,807-size*f),(450+size,807+size*f),white,8)
  return b
 if i==6:return b
 useMany=i==11 or (i==8 and j>=.28*(n-1)) or (i==10 and j>=.38*(n-1))
 shift=(j%62)/61
 for col in (range(0,16,2) if useMany else [7]):
  x=248+27*col;y=round(347+205*shift)
  if 391<y<492:continue
  d.ellipse((x-9,y-9,x+9,y+9),fill=gold,outline=navy,width=2)
 if i==10:
  tag(d,784,179,'입력',38,white);tag(d,781,697,'출력',38,mint)
 if i in (7,8,11):
  c=7 if i==7 else round(2+min(1,j/max(1,n-1))*10)
  for y in (23,552):
   x=235+27*c;yy=y+135
   d.rectangle((x-1,yy-1,x+28,yy+28),outline=white,width=3)
 return b
e.grid=revised
def run():
 e.check_inputs()
 assert sha(e.media/'master.m4a')==read(baseqa/'levels.json')['aac']
 store(qa/'levels.json',read(baseqa/'levels.json'))
 segs=e.captions()
 assert all(sha(dest/k)==first['files'][k] for k in ('ko.srt','en.srt'))
 if sys.argv[1:]==['preview']:e.pilot(segs)
 elif sys.argv[1:]==['encode']:
  assert (qa/'proof.jpg').exists()
  store(qa/'change.json',dict(source=sha(Path(__file__)),basis=sha(baseqa/'validation.json'),plan=e.h,firstFiles=first['files'],preview=sha(qa/'proof.jpg')))
  e.encode(segs)
 elif sys.argv[1:]==['verify']:
  assert sha(Path(__file__))==read(qa/'change.json')['source']
  v.run()
  latest=read(qa/'validation.json')
  assert latest['audio']==first['audio']
  print('Same AAC decoded audio and KO/EN cues',version)
 else:raise ValueError('preview, encode or verify')
if __name__=='__main__':run()
