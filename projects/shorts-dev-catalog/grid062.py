"""Pair every visible marker with the corresponding Unity projection."""
import csv, math
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ink='#0b2033';mint='#7ff8d8';white='#f4f9ff';gold='#ffdf59';orange='#ff9977';cyan='#6ceaff'
@lru_cache(None)
def face(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
@lru_cache(maxsize=1)
def trace(folder):
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


from score062 import pose,TICKS,VIEWS
instructions={
 3:'화면 아래를 보세요',4:'이 자리에 우편차를 놓아요',5:'위에서 본 도로예요',6:'차 대신 지도를 움직여요',7:'출발선이 아래로 지나가죠?',8:'그런데 어딘가 어색해요',
 9:'위쪽 도로의 폭을 재 볼게요',10:'위아래 길의 폭이 같아요',11:'그림 전체를 줄이면?',12:'아래쪽까지 같이 줄었어요',
 15:'이 길은 뭘로 만들었을까요?',16:'가운데 조각을 꺼내요',17:'조각 한 장이 타일이에요',18:'같은 타일을 이어 볼게요',19:'다섯 장이 길 하나가 됐어요',
 20:'노란 점을 따라가 보세요',21:'오른쪽으로 하나, 위로 하나',22:'가로와 세로 위치를 적어요',23:'오른쪽으로 반 칸',24:'위로도 반 칸',25:'모든 점이 똑같이 이동했어요',
 26:'가로로만 늘려요',27:'세로는 그대로예요',28:'빨간 점을 중심으로 회전',29:'아래 두 점은 고정해요',30:'이런 변화를 한데 부르는 말',31:'노란 두 변을 보세요',32:'양옆은 여전히 나란해요',
 35:'한 장짜리 지도로 돌아가요',36:'지도 전체를 돌려요',37:'우편차는 그대로예요',38:'지도를 한 번에 바꾸면',39:'두 변을 모을 수 없어요',40:'어디를 나누면 좋을까요?',
 41:'브라운관을 느리게 보면',42:'빛나는 점이 가로로 지나가요',43:'한 줄을 그린 뒤 다음 줄로',
 44:'슈퍼 패미컴의 배경 기능',45:'지도 전체를 돌리고 확대해요',46:'한 줄씩 다르게 바꾸면?',47:'차 바로 앞의 노란 줄',48:'네 칸을 화면 가득 펼쳐요',49:'가운데 두 칸이 도로예요',50:'가까운 길은 화면의 절반',
 53:'먼 곳에서 한 줄 더 읽어요',54:'이번에는 열두 칸이에요',55:'같은 너비에 맞춰 봐요',56:'노란 길은 그대로 두 칸',57:'열두 칸 중 두 칸',58:'먼 길은 화면의 육분의 일',59:'가까운 길의 삼분의 일',
 60:'위는 지도, 아래는 화면이에요',61:'위로 갈수록 넓게 읽어요',62:'화면 속 길은 좁아져요',63:'지도 위의 길은 그대로예요',64:'방향을 바꾸면 어떻게 될까요?',65:'읽는 줄도 함께 돌아요',
 68:'건물을 지도에 그리면?',69:'건물도 길에 누워 버려요',70:'건물을 어디에 놓을까요?',71:'먼 풍경을 위로 보내요',72:'아래쪽은 움직이는 길이에요',73:'길 옆에서 바라보면',74:'도로 아래에 도시가 있어요'
}
assert set(instructions)==set(VIEWS)

def notes(s):
 i=s['id']
 if i<=8:return '고정된 자리','우편차' if i<6 else '지도만 이동'
 if i<=12:return '위쪽 폭','아래쪽과 같음' if i>=10 else '민트색'
 if i<=19:return '타일 한 장','도로 조각' if i<18 else '반복해서 배치'
 if i<=25:
  x,y=s['corners'][:2]
  return f'가로  {x:.1f}칸',f'세로  {y:.1f}칸'
 if i<=27:return '높이는 한 칸',f"가로  {1+s['t'] if i==26 else 2:.1f}칸"
 if i<=29:return '중심 고정' if i==28 else '아래쪽 고정','회전' if i==28 else '윗변 밀기'
 if i<=32:return '아핀 변환','평행 유지' if i>=31 else '이동 · 확대 · 회전'
 if i<=40:return '지도 전체','한 번에 회전' if i<=37 else '두 변은 평행'
 if i<=43:return '느린 시연',f"다 그린 줄  {int(s['sweep'])}개"
 if i<=46:return '모드 세븐','회전과 확대' if i!=46 else '한 줄씩 설정'
 if i<=50:return '가까운 줄','두 칸 / 네 칸' if i>=49 else '네 칸'
 if i<=59:return '먼 줄  2 / 12' if i>=55 else '먼 줄  12칸','가까운 줄  2 / 4'
 if i<=65:return '위  지도','아래  읽은 결과'
 if i<=70:return '지도 위 그림','건물도 평면'
 if i<=72:return '위  먼 도시','아래  도로'
 return '도시 위의 길','옆에서 본 모습'

def guides(d,row,s):
 i=s['id']
 d.rounded_rectangle((60,4,842,79),radius=18,fill=ink)
 say(d,451,41,instructions[i],white,41,753)
 for j,(word,col) in enumerate(zip(notes(s),(white,gold),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,36,402)

def panel(folder,index,s):
 row=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 im=plate(folder,index).copy()
 guides(ImageDraw.Draw(im),row,s)
 return im


def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
