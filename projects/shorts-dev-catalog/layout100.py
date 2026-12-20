"""BeamNG.drive. Use the v3 caption tile, drawn underneath the clean canvas for the two-output encode."""
import functools, math
from PIL import Image, ImageDraw, ImageFont
from series import R, read, sha

mint='#79e3ce'
white='#f5f5f5'
navy='#101d32'
gold='#edce83'

title=('빔엔지 드라이브의 차는','왜 기울다 못해 찌그러질까?')
game_questions=(
    '오른쪽 바퀴와 차 지붕을 보세요','착지할 때 바퀴만 움직일까요?',
    '먼저 닿는 곳은 어디일까요?','차가 향한 쪽으로 달리고 있나요?',
    '이번에는 어디까지 기울까요?','차체를 덮은 초록 선은 뭘까요?',
    '바퀴에도 선이 필요할까요?','트럭 앞 청록색 차를 보세요')
demo_questions=(
    '바퀴를 숨겨도 기울까요?','무엇이 턱을 알아챘을까요?',
    '바퀴 하나에 선 하나','네 곳을 따로 재는 이유는?',
    '차를 받치는 네 개의 스프링','턱이 오른쪽에만 있다면?',
    '턱을 밟은 쪽이 더 눌려요','차의 어느 쪽이 먼저 들릴까요?',
    '두 바퀴가 함께 밟는다면?','턱을 지난 뒤에도 왜 흔들릴까요?',
    '흔들림을 줄이려면?','둥근 바퀴는 언제 닿을까요?',
    '그 순간 선은 어디를 짚을까요?','턱에 파묻히는 이유',
    '같은 높이인데 한쪽만 헛돈다면?','바퀴가 돈 만큼 갔을까요?',
    '한 바퀴에 2미터라면?','안 미끄러질 때 갈 거리',
    '실제로 움직인 거리를 빼면?','바퀴는 어디를 향할까요?',
    '차는 어디로 갈까요?','옆으로 밀릴 때 받는 힘',
    '각도가 커질수록 잘 버틸까요?','코너를 돌기 더 어려운 이유',
    '덜 기울게 하려면?','기울어질 때 되미는 힘을 키우면?',
    '같은 힘으로 다시 비교해 볼까요?','미끄러진 뒤 느려진다면?',
    '앞으로 살짝 밀어 준다면?','통째로 움직이는 모형의 한계',
    '차체를 작은 점들로 나누면?','한 점을 누르면 옆은 어떻게 될까요?',
    '바퀴를 점과 선으로 만들면?','무게를 실으면 어디가 휠까요?',
    '살짝 눌렀다가 놓으면?','더 세게 누르면 뭐가 다를까요?',
    '돌아갈 길이 자체가 바뀌어요','왜 찌그러진 채로 남을까요?',
    '기울기만 알고 싶을 때','찌그러진 곳까지 알고 싶을 때')
sections={k+str(i):s for k,strings in [('D',demo_questions),('G',game_questions)]
          for i,s in enumerate(strings,1)}

@functools.lru_cache(None)
def font(n,bold=True):
 f=ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf' if bold else 'NotoSansKR-VF.ttf'),n)
 if not bold:f.set_variation_by_name('Medium')
 return f
@functools.lru_cache(maxsize=400)
def ink_box(s,n,bold):
 f=font(n,bold)
 mask,(left,top)=f.getmask2(s,mode='L')
 x,y,u,v=mask.getbbox()
 return left+x,top+y,left+u,top+v

def text(d,x,y,s,n,color,limit=892,bold=True):
 while font(n,bold).getlength(s)>limit:n-=1
 f=font(n,bold)
 l,t,r,z=ink_box(s,n,bold)
 d.text((round(x-(l+r)/2),round(y-(t+z)/2)),s,color,font=f)
 return n
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,title[0],60,white)
 text(d,540,238,title[1],51,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 face=font(z,False)
 if face.getlength(s)>731 and ' ' in s:
  # Break on a complete word, keeping the Korean number and unit together.
  choices=[(s[:j],s[j+1:]) for j,char in enumerate(s) if char==' ']
  good=[pair for pair in choices if not pair[1].startswith(('센티미터','세게','도일','도','도가','도로','배','이 초','초.','밀리초','미터','마리','개','칸','번째','더','만','수 ','일만','곳','번','쪽','걸음','점은','칸은','점이','점도'))]
  lines=min(good or choices,key=lambda pair:max(face.getlength(part)for part in pair))
 else:lines=[s]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;ht=32*len(lines)+14
 d.rectangle((554-w,2062-ht,554+w,2062+ht),'#074c32')
 d.rectangle((540-w,2040-ht,540+w,2040+ht),'white','#161b18',3)
 for j,l in enumerate(lines):text(d,540,2040+(2*j-len(lines)+1)*32,l,z,'#080b09',808,False)
 if c['id'] in (2,70):
  react=cat('puzzled' if c['id']==2 else 'relief').resize((88,88),Image.Resampling.LANCZOS)
  im.paste(react,(496,1386),react.getchannel('A'))
 return im
@functools.lru_cache(None)
def cat(p):
 row=next(z for z in read(R/'shared/assets/branding/cat-reactions-v1/provenance.json')['assets'] if z['pose']==p)
 assert sha(R/row['path'])==row['sha256']
 return Image.open(R/row['path']).convert('RGBA').resize((159,159),Image.Resampling.LANCZOS)
