"""Original 1920 x 1080 lesson plates, placed over or alongside supplied and local footage."""
from pathlib import Path
import base64,io,math,sys,subprocess as sp
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageOps
from bs4 import BeautifulSoup
P=Path(__file__).resolve().parent
R=P.parents[2]
V=P/'local/tutorial'
G=V/'honey'
E=V/'edit'
E.mkdir(exist_ok=True)
S=Path('D:/Github/WildmarkLibrary/SaveTwitter.Net_HjlNhi4XzBa8DY0R_(1080p).mp4')
branding=R/'projects/animation-assigning/production/local/grid-v1/edit'
Y='#ffd166';M='#78ddc8';W='#fafbf6';D='#0b1414';L='#abc4bc';O='#ff927d';ink='#172321'
def assets():
 soup=BeautifulSoup((G/'docs/Honey.html').read_text(encoding='utf8'),'html.parser')
 for i,im in enumerate(soup.find_all('img')):
  if 0<i<25:(V/f'pic{i}').write_bytes(base64.b64decode(im['src'].split(',',1)[1]))
@lru_cache(None)
def font(s,wt=700):
 if wt=='code':return ImageFont.truetype('C:/Windows/Fonts/consola.ttf',s)
 f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',s)
 f.set_variation_by_axes([wt])
 return f
def tx(x,y,msg,s=48,col=W,w=700,anchor='lm',maxw=1760):
 while font(s,w).getlength(msg)>maxw:s-=1
 draw.text((x,y),msg,fill=col,font=font(s,w),anchor=anchor)
def rule(points,col=M,width=4):draw.line(points,col,width,joint='curve')
def rect(box,col,rad=0,edge=None,thick=2):draw.rounded_rectangle(box,rad,col,edge,thick)
def ring(x,y,r,c):draw.ellipse((x-r,y-r,x+r,y+r),outline=c,width=7)
def photo(i,box,crop=None,align=(.5,.5)):
 a=Image.open(V/f'pic{i}' if type(i)==int else i).convert('RGBA')
 if crop:a=a.crop(crop)
 x,y,w,h=box
 a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS)
 im.paste(a,(x+int((w-a.width)*align[0]),y+int((h-a.height)*align[1])),a)
def top(n,title,ref=''):
 tx(82,80,n,34,Y,800)
 tx(82,164,title,68,W,800,maxw=1420)
 tx(1838,79,ref,32,L,'code','rm')
 rule([(82,238),(1838,238)],'#405351',2)
def note(a,b):
 tx(90,795,a,35,M);tx(90,855,b,45,W)
def code(x,y,s,col=W,size=44,limit=1700):
 tx(x,y,s,size,col,'code',maxw=limit)
def card(k):
 global im,draw
 im=Image.new('RGB',(1920,1080),D);draw=ImageDraw.Draw(im)
 if k=='repo':
  top('시작하기   /   GitHub','azakhary / honey-greenhouse','Three.js  +  NixieFX')
  photo(V/'guide.png',(805,281,1043,600))
  for j,(a,b) in enumerate([('docs/README.md','제작 순서와 프롬프트 19개'),('docs/Honey.html','마우스로 전후 비교하기'),('src/skills.js','스킬이 발동하는 시간')]):
   y=339+j*202
   code(98,y,a,Y if j<2 else M,49);tx(98,y+70,b,38)
 elif k=='guide':
  im=Image.open(V/'guide.png').convert('RGB');draw=ImageDraw.Draw(im)
  rect((0,778,1920,1080),D);code(100,846,'docs/Honey.html    >    Download raw file',Y,49)
  tx(1810,846,'저장한 파일 열기',41,W,700,'rm')
 elif k in ['turn','prompt']:
  top('01   /   모델링','그림마다 측정할 곳을 정한다','docs  /  01 – 03')
  photo(4,(80,266,1310,541),(298,51,1478,753))
  for j,(a,b) in enumerate([('정면','너비'),('옆면','깊이'),('뒷면','부착 위치')]):
   y=348+146*j
   tx(1410,y,a,39,L);tx(1560,y,b,47,Y)
  if k=='prompt':tx(92,849,'“세 방향을 같은 크기로 그리고, 발바닥 높이를 맞춰 줘.”',48,M)
  else:tx(92,849,'캐릭터 시트 제작    /    이미지 생성 도구에 정면 그림 첨부',43,M)
 elif k in ['width','rings']:
  top('01   /   모델링','헬멧을 가로로 자르면','docs  /  02')
  for j,(x1,x2,word) in enumerate([(372,745,'정면   /   너비'),(1106,1478,'옆면   /   깊이')]):
   x=84+446*j
   photo(13,(x,295,431,425),(x1,54,x2,414))
   rule([(x+32,476),(x+398,476)],'#d33c43',6)
   tx(x+216,773,word,39,Y,700,'mm')
  cx=1394
  if k=='width':
   draw.ellipse((1124,450,1664,580),fill='#835428',outline=Y,width=6)
   rule([(1124,515),(1664,515)],W,4);rule([(1294,575),(1494,454)],M,5)
   tx(cx,388,'같은 높이의 단면',45,W,700,'mm')
   tx(cx,678,'반너비 131    ·    앞 148    ·    뒤 113',35,Y,700,'mm')
   tx(cx,751,'가이드에 나온 도면의 단위',32,L,500,'mm')
  else:
   for j in range(16):
    a=j*math.pi/8
    pts=[]
    for h in range(0,91,5):
     t=math.radians(h)
     pts.append((cx+302*math.cos(a)*math.cos(t),665-310*math.sin(t)+89*math.sin(a)*math.cos(t)))
    rule(pts,'#bb8332',3)
   for h in [0,14,28,42,56,70,84]:
    t=math.radians(h);y=665-310*math.sin(t);r=302*math.cos(t)
    draw.ellipse((cx-r,y-r*.295,cx+r,y+r*.295),outline=Y,width=5)
   tx(cx,819,'Claude Code 요청 예시',33,M,700,'mm')
   tx(cx,867,'“단면 표를 Three.js 메시로 연결해 줘.”',36,W,700,'mm')
 elif k in ('closed','gap','both'):
  top('01   /   모델링','장갑을 고칠 땐 빈 공간을 설명한다','docs  /  04')
  rect((94,279,428,867),'#c7d4d1')
  photo(2 if k!='both' else 1,(94,283,334,580))
  ring(172,597,49,'#d34234')
  for j,i in enumerate([2,1]):
   x=516+657*j
   if j and k=='closed': continue
   if j and k=='gap':
    for m,txt in enumerate(['“엄지 끝을 떼고','손가락 사이로','배경이 보이게 해 줘.”']):tx(x+14,426+m*78,txt,53,M)
    continue
   rect((x,279,x+584,771),'#cfdbd7')
   photo(i,(x,279,584,492),(0,354,128,500))
   l=x+76+int(62*492/146);y=279+int((447-354)*492/146)
   ring(l,y,59,'#bf3930' if not j else '#00655e')
   tx(x+292,833,['처음   /   닫힌 틈','수정   /   열린 틈'][j],42,[O,M][j],700,'mm')
 elif k=='palette':
  top('02   /   셀 셰이딩','같은 갑옷에 쓰는 세 가지 색','src/character/armor.js')
  rect((89,290,824,849),'#c2cac7')
  photo(1,(89,290,735,559),(0,0,336,260))
  for j,(a,c) in enumerate([('빛을 받는 면','#F6B432'),('그늘진 면','#C97C1E'),('윤곽선','#2E1505')]):
   y=368+186*j; rect((940,y-58,1090,y+58),c,10,'#b0a17d')
   tx(1144,y,a,46);code(1573,y,c,Y,46)
 elif k=='feet':
  top('03   /   애니메이션','무릎을 굽혀도 발은 그 자리에','docs  /  10')
  rect((88,295,1000,831),'#eee')
  photo(14,(88,295,912,536),(0,0,493,282))
  for x in (205,820):
   rule([(x-89,767),(x+89,767)],'#b53924',10)
  for j,(a,b) in enumerate([('착지','발바닥의 위치와 방향 기록'),('버티기','발을 고정하고 무릎을 조정'),('이탈','발이 떨어질 때 고정 해제')]):
   tx(1080,341+j*172,a,37,M);tx(1080,405+j*172,b,43,W,700,maxw=740)
 elif k=='coords':
  top('04   /   이펙트','점 하나가 움직인 길을 저장한다','VAT   /   simplified example')
  for j,(xx,yy,hh) in enumerate([(0,0,0),(19,28,0),(40,35,0),(57,25,0),(76,0,0)]):
   x=136+j*189;y=664-yy*9
   if j:rule([(x-189,prev),(x,y)],Y,5)
   prev=y
   draw.ellipse((x-15,y-15,x+15,y+15),fill=Y)
   rule([(x,y+21),(x,715)],'#49645b',2)
   tx(x,761,str(j+1),34,L,700,'mm')
  tx(508,836,'시간 순서',36,M,700,'mm')
  tx(1030,513,'→',67,Y)
  for j,xyz in enumerate(['0,   0,  0','19, 28,  0','40, 35,  0','57, 25,  0','76,  0,  0']):
   tx(1230,343+j*93,str(j+1),38,L)
   code(1350,343+j*93,xyz,Y,49)
  tx(1228,838,'좌표 예시   (X, Y, Z)',37,M)
 elif k=='vat':
  top('04   /   이펙트','그림 파일에 움직임을 저장한다','public/vfx/honey/vat.glsl')
  a=Image.open(G/'public/vfx/honey/honey-crown.png')
  x=90
  a=a.crop((0,0,min(480,a.width),min(280,a.height))).resize((611,400),Image.Resampling.NEAREST)
  im.paste(a,(x,313))
  tx(90,775,'honey-crown.png',41,Y,'code');tx(90,836,'좌표를 담은 텍스처 일부',34,L)
  tx(772,507,'→',66,M)
  for j,f in enumerate([43,53,72]):
   x=889+j*311
   photo(V/f'original/{f:03}.jpg',(x,313,303,401),(360,70,1560,1030))
   tx(x+151,697,['솟기','펼치기','흩어지기'][j],35,W,700,'mm')
  tx(910,827,'정점 애니메이션 텍스처   /   VAT',44,M)
 elif k.startswith('shell'):
  idx=int(k[-1]);top('05   /   직접 실행','내 컴퓨터에서 게임 열기','Node.js 24   /   Git   /   WebGL 2')
  rect((85,300,1835,739),'#152525',14)
  for j,txt in enumerate(['git -c core.autocrlf=false clone https://github.com/azakhary/honey-greenhouse.git','cd honey-greenhouse','npm ci','npm run dev']):
   y=368+j*96
   code(121,y,'>',M,41);code(176,y,txt,Y if (idx==0 and j<2 or idx==1 and j>=2) else W,40,1600)
  tx(91,826,['Windows에서 파일 줄바꿈 유지   ·   이 저장소에만 적용','설치가 끝나면 개발 서버 실행   ·   터미널은 열어 두세요'][idx],38,L)
 elif k=='url':
  top('05   /   연습 모드','주소 끝에 ?practice=1 붙이기','src/combat/save.js')
  code(94,337,'http://localhost:5173/',W,54)
  code(94+font(54,'code').getlength('http://localhost:5173/'),337,'?practice=1',Y,54)
  tx(1838,337,'포트 번호는 실행 결과에 따라 달라져요',30,L,500,'rm')
  photo(19,(93,419,751,430))
  for j,a in enumerate('Sweep Strike Burst Claw Bell Bloom Sunwheel Storm'.split()):
   x=929+(j//4)*463;y=475+(j%4)*103
   rect((x,y-33,x+68,y+33),Y if j==2 else '#28403c',8);tx(x+34,y,str(j+1),38,D if j==2 else W,800,'mm')
   code(x+96,y,a,Y if j==2 else W,43)
 elif k.startswith('code'):
  top('06   /   타이밍 실험','숫자 3을 누르면 언제 터질까?','src/skills.js')
  rect((83,289,1835,447),'#162b28',10)
  text=next(z.strip().rstrip(',') for z in (G/'src/skills.js').read_text().splitlines() if "name:'Burst'" in z)
  code(119,369,text,W,38,1685)
  for j,(s,detail) in enumerate([('cooldown: 3.8','다시 쓸 때까지 3.8초'),('delay: .32','효과가 나오기까지 0.32초')]):
   x=98+890*j
   code(x,556,s,[L,Y][j],60); tx(x,656,detail,44)
  if k=='code2':tx(988,796,'실험    delay: 0    →    저장 후 다시 3번',41,M)
  else:tx(94,804,'Burst   /   honey-charge',38,M,'code')
 elif k=='last':
  top('정리   /   만드는 순서','같은 조건에서 한 가지씩 바꿔 보기','Honey Greenhouse')
  for j,(a,b,f) in enumerate([('모델링','카메라 각도 고정',13),('애니메이션','발바닥의 접지 확인',14),('이펙트','자세에 맞춰 발동',V/'original/051.jpg')]):
   x=87+j*592;rect((x,305,x+556,661),'#e6e9e8')
   photo(f,(x,305,556,356),[(360,50,735,412),(0,0,493,307),(230,65,1670,980)][j])
   tx(x,724,a,38,M);tx(x,806,b,46,W)
 else:raise ValueError(k)
 return im
if __name__=='__main__':
 assets()
 for k in 'repo guide turn prompt width rings closed gap both palette feet coords vat shell0 shell1 url code1 code2 last'.split():
  card(k).save(V/(k+'.png'))
