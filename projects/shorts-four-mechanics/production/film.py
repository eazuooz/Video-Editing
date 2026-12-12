from take import *
from PIL import ImageDraw,ImageFont
from functools import lru_cache
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
gold='#edce83';mint='#79e3ce';white='#f5f5f5';red='#ff858a';navy='#101d32';ink='#061024'
tags={
'01':['슬라임 연못  ·  색만 다른 세 친구','그림 데이터는 몇 장일까?','픽셀  ·  그림을 이루는 점','RGB  ·  빨강 + 초록 + 파랑','8 + 8 + 8 = 24비트','같은 색을 매번 기록하면?','색은 한 번씩만 기록','팔레트  ·  번호별 색상표','몸통의 번호는 3','4비트  ·  0부터 15까지','번호표 + 팔레트','3번 칸을 바꿔 보세요','몸통만 빨강에서 파랑으로','눈은 1번  ·  몸통은 3번','같은 번호표로 다른 친구 만들기'],
'02':['옥상 우편배달  ·  같은 점프 두 번','왼쪽 배달부의 발을 보세요','가운데 십자선이 기준','오른쪽 카메라는 조금 늦게','발이 십자선을 벗어납니다','점프 높이는 양쪽이 같아요','남은 거리에 따라 움직이기','한 단계에 남은 거리의 10%','100칸의 10%는 10칸','90칸의 10%는 9칸','간격이 줄면 이동량도 줄어요','열쇠를 줍는 짧은 왕복','경계 안  ·  화면 고정','경계를 밀면 화면도 이동','데드 존  ·  따라가지 않는 구역','지붕 끝 깃발을 보세요'],
'03':['별빛 버섯 숲  ·  카메라의 눈','아래쪽에서 테두리를 보세요','주황색 카메라를 따라 회전','두께가 없는 그림 한 장','빌보드  ·  카메라를 향한 평면','별빛과 버섯은 어떻게 다를까?','아래쪽 노란 선이 모두 평행','화면 정렬  ·  같은 방향','반딧불 세 마리를 보세요','양옆의 노란 선을 비교하세요','시점 정렬  ·  한 점을 향해','버섯도 시점을 따라가면?','위에서 보니 줄기까지 기울어요','축 정렬  ·  세로축 고정','뿌리는 땅에, 얼굴은 카메라에','멀리 있는 버섯까지 그림 한 장씩'],
'04':['번개 정원  ·  귀 끝을 보세요','같은 순간에 판정 표시','두 상자가 만날까?','빨강  공격 범위   /   초록  피격 범위','두 상자가 겹치면 체력 감소','귀는 초록 상자 바깥','살짝 스치면 통과','별을 잡는 범위는 더 넓게','손끝에 걸쳐도 성공','언제 켜지느냐도 중요해요','노랑  ·  미리 알리는 시간','빨강  ·  지금부터 위험','경고가 켜지면 오른쪽으로','구르는 동안만 무적','겹쳐도 초록 상자가 없어요','이번에는 몸통에 명중','히트 스톱  ·  짧은 멈춤','체력 한 칸이 사라지는 순간']}
@lru_cache(None)
def font(z,b=True):
 f=ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf' if b else 'NotoSansKR-VF.ttf'),z)
 if not b:f.set_variation_by_name('Medium')
 return f
def txt(d,x,y,s,z,col=white,b=True,maxw=930):
 while font(z,b).getlength(s)>maxw:z-=1
 f=font(z,b);l,t,r,h=d.textbbox((0,0),s,font=f)
 d.text((round(x-(r+l)/2),round(y-(t+h)/2)),s,col,font=f)
 return z
def ease(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
@lru_cache(2)
def label(k,i):
 ep=read(H/f'timeline-{k}.json');c=ep['cues'][i]
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 txt(d,540,137,ep['top'],78,maxw=896);txt(d,540,238,ep['bot'],80,gold,maxw=896)
 txt(d,540,345,tags[k][i],41,mint,maxw=890)
 s=c['ko'];z=49
 if font(z,False).getlength(s)>794:
  splits=[s.split()[:j] for j in range(1,len(s.split()))]
  lines=min([[' '.join(x),' '.join(s.split()[len(x):])] for x in splits],key=lambda l:max(font(z,False).getlength(x) for x in l)+ (120 if l[1].split()[0] in ['수','게','때','건','더','비트죠.','칸이에요.'] else 0))
 else:lines=[s]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;h=32*len(lines)+14
 d.rectangle((554-w,2054-h,554+w,2054+h),'#073c32')
 d.rectangle((540-w,2040-h,540+w,2040+h),'white','#161b18',3)
 for j,s in enumerate(lines):txt(d,540,2040+(2*j-len(lines)+1)*32,s,z,'#080b09',False)
 return np.asarray(im)
def chip(d,x,y,s,c=mint,z=34):
 w=int(font(z).getlength(s)/2)+21
 d.rounded_rectangle((x-w,y-32,x+w,y+32),14,fill=ink,outline=c,width=2)
 txt(d,x,y,s,z,c)
@lru_cache(None)
def pal_base(i,swap):
 g=read(W/'sprites/grid.json');colors=g['colors'];rows=g['rows']
 if swap:colors[3]=colors[8]
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 direct=i<6;cell=47 if direct else 40
 x0=492-cell*8 if direct else 36;y0=77 if direct else 125
 for j,row in enumerate(rows):
  for h,v in enumerate(row):
   x=x0+h*cell;y=y0+j*cell;v=int(v)
   d.rectangle((x,y,x+cell-2,y+cell-2),fill=colors[v] if v else '#1b2e46')
   if v and not direct:txt(d,x+cell//2,y+cell//2,str(v),23,white if v==1 else ink)
 if direct:
  chip(d,492,68,'16 × 16  ·  256픽셀')
  for j,(s,c) in enumerate(zip(['R   255','G   89','B   94'],[red,mint,'#90baff'])):chip(d,263+j*229,884,s,c,36)
 else:
  chip(d,343,78,'그림에 남는 번호')
  txt(d,822,82,'팔레트',34,gold)
  for j,c in enumerate(colors):
   x=719+(j//8)*116;y=149+j%8*74
   d.rounded_rectangle((x,y,x+96,y+60),9,fill=c if j else '#213451',outline=gold if j==3 else '#44627a',width=4 if j==3 else 1)
   txt(d,x+48,y+30,str(j),29,white if j in (0,1,7) else ink)
  l={6:'반복되는 색을 모아요',7:'색 하나에 번호 하나',8:'3번 = 빨간 몸통',9:'0000 ~ 1111  →  16가지',10:'픽셀 128B + 색상표 48B',11:'3번  |  빨강 → 파랑',12:'1번 눈은 그대로',13:'같은 그림, 다른 색상표'}[i]
  txt(d,492,830,l,48,gold)
  txt(d,492,917,'16 × 16  ·  RGB 색상표 16칸  ·  파일 헤더 제외',28,mint)
 return im
def palette(i,u):
 im=pal_base(i,i>11 or i==11 and u>.56).copy();d=ImageDraw.Draw(im)
 if i<6:
  for j,row in enumerate(read(W/'sprites/grid.json')['rows']):
   for h,v in enumerate(row):
    if (j,h)==(7,5) or i==5 and v=='3' and (j*16+h)<256*u:
     x=116+47*h;y=77+47*j
     d.rectangle((x,y,x+46,y+46),outline='#fff5b4',width=4)
  x=116+47*5+23;y=77+47*7+23
  b=33+round(Sin(u*11)*4);d.ellipse((x-b,y-b,x+b,y+b),outline='white',width=5)
  if i>2:d.line([(x,y+b),(x,779),(492,779),(492,834)],fill=gold,width=5)
  if i in (3,4):
   for j,col in enumerate([red,mint,'#90baff']):
    cx=263+j*229
    if i==3 and u*3<j:d.rectangle((cx-111,848,cx+111,928),navy)
    elif i==4:
     for k in range(8):
      pos=cx-91+k*23
      d.rectangle((pos,939,pos+18,958),fill=col if u*30>=j*8+k else '#354965')
 else:
  x=36+40*5+20;y=125+40*7+20
  if i==13:x=36+40*7+20
  ty=149+74*(1 if i==13 else 3)+30
  d.line([(x,y),(x,ty),(705,ty)],fill=gold,width=4)
  px=round(x+(705-x)*ease(u));d.ellipse((px-9,ty-9,px+9,ty+9),fill=white)
  d.rectangle((x-21,y-21,x+21,y+21),outline=white,width=4)
 return im
def graph(i,u):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 k={6:0,7:0,8:ease(u*1.7),9:1+ease(u*1.7),10:2+43*ease(u)}[i]
 val=100*(1-.9**k);px=round(100+val*7.7)
 txt(d,492,86,'현재 위치 + 남은 거리 × 0.1',48,gold)
 d.line((100,282,870,282),fill='#45617b',width=6)
 d.line((px,282,870,282),fill=mint,width=6)
 for x,c in [(870,gold),(px,mint)]:d.ellipse((x-17,265,x+17,299),fill=c)
 txt(d,870,215,'목표 100',31,gold)
 if i in (6,7,8,9):
  chip(d,427,208,['얼마나 따라갈까?','남은 거리의 10%','0 + 10 = 10','10 + 9 = 19'][i-6],mint,33)
  if i==7:d.line((100,282,100+77*ease(u),282),fill=gold,width=16)
 txt(d,min(820,px+18),353,f'위치 {val:.1f}',33,mint)
 for j in range(5):
  y=820-90*j;d.line((124,y,897,y),fill='#364863',width=2);txt(d,72,y,str(j*25),25)
 d.line((124,460,124,821,898,821),fill=white,width=3)
 pts=[(124+17*j,820-360*(1-.9**j)) for j in range(int(k)+1)]+[(124+17*k,820-3.6*val)]
 d.line(pts,fill=mint,width=8);x,y=pts[-1];d.ellipse((x-10,y-10,x+10,y+10),fill=white)
 txt(d,502,900,'같은 시간 간격으로 한 단계씩  →',34)
 return im
Sin=math.sin
@lru_cache(None)
def cat(p):
 row=next(q for q in read(R/'shared/assets/branding/cat-reactions-v1/provenance.json')['assets'] if q['pose']==p)
 assert sha(R/row['path'])==row['sha256']
 return Image.open(R/row['path']).convert('RGBA').resize((159,159),Image.Resampling.LANCZOS)
@lru_cache(None)
def film_marks(k,i):
 im=Image.new('RGBA',(984,984));d=ImageDraw.Draw(im)
 if k=='02' and i<6:
  d.line((492,0,492,984),fill=ink,width=10)
  chip(d,246,78,'즉시 추적',gold);chip(d,738,78,'느린 추적')
 if k=='03':
  d.line((0,492,984,492),fill=ink,width=11)
  chip(d,166,53,'플레이 화면',mint,29);chip(d,166,548,'옆에서 본 구조',gold,29)
 if k=='04':chip(d,492,154,['공격  ·  히트박스','피격  ·  허트박스'][i-2] if i in [2,3] else '번개 정원   /   연습 모드',red if i==2 else mint,30)
 return im
def panel(k,i,c,f,pilot):
 u=f/c['count'];n=c['start']+f
 if diagram(k,i):return np.asarray((palette if k=='01' else graph)(i,u))
 pic=W/('pilot2' if pilot else 'capture')/f"{int(k)}-{n:05d}.jpg"
 with Image.open(pic) as src:
  assert src.size==(1080,1080),pic
  b=np.array(src.resize((984,984),Image.Resampling.BILINEAR))
 if k=='01':return b
 m=film_marks(k,i)
 for x,y,w,h in ([(0,0,984,124),(487,124,11,860)] if k=='02' and i<6 else [(0,0,350,90),(0,484,984,110)] if k=='03' else [(190,110,610,90)] if k=='04' else []):
  a=np.asarray(m.crop((x,y,x+w,y+h)));patch=b[y:y+h,x:x+w];mask=a[:,:,3]>0
  patch[mask]=a[:,:,:3][mask]
 return b
def compose(k,i,c,f,pilot=False):
 im=label(k,i).copy();b=panel(k,i,c,f,pilot)
 if i in [0,len(episodes[k]['cues'])-1] and f<130:
  e=min(ease(f/12),ease((min(130,c['count'])-f)/12))
  x=788;y=799+round((1-e)*20);p=np.asarray(cat('puzzled' if i==0 else 'relief'))
  a=p[:,:,3:]*e/255
  b[y:y+159,x:x+159]=(1-a)*b[y:y+159,x:x+159]+a*p[:,:,:3]
 im[396:1380,48:1032]=b
 return im
def preview(k,pilot=True):
 ep=read(H/f'timeline-{k}.json');sheet=Image.new('RGB',(5*228,math.ceil(len(ep['cues'])/5)*404),'#202434')
 for i,c in enumerate(ep['cues']):
  a=compose(k,i,c,c['count']//2,pilot);a[1480:1720]=a[1920:];pic=Image.fromarray(a[:1920])
  sheet.paste(pic.resize((225,400)),(i%5*228,i//5*404))
 sheet.save(Q/f'layout-{k}.jpg',quality=93)
if __name__=='__main__':
 for k in sys.argv[1:] or episodes:preview(k)
