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


from score063 import pose,TICKS,VIEWS
instructions={3: '자동차의 옆모습을 봐요', 4: '앞유리와 지붕을 이으면?', 5: '직선끼리 만나면 꺾여요', 6: '모서리를 둥글게 하려면?', 7: '자동차를 설계한 기술자', 8: '차체를 매끈하게 다듬어요', 11: '이 길의 모양을 따라가 봐요', 12: '점 몇 개로 그리는 곡선', 13: '양 끝에 점을 하나씩 놓아요', 14: '두 점 사이의 절반은 어디죠?', 15: '한가운데에 도착했어요', 16: '처음부터 끝까지 움직여요', 17: '빨간 점이 간 자리가 직선이죠', 18: '같은 비율로 사이를 찾아요', 19: '세 번째 점을 위로 올려요', 20: '꼭대기를 직접 지나가면?', 21: '내려갈 때 방향이 꺾여요', 22: '꼭대기에서 얼마나 떨어질까요?', 23: '왼쪽 선을 따라 절반만 올라요', 24: '오른쪽 선도 절반만 내려가요', 25: '파란 구슬 두 개가 보이죠?', 26: '두 구슬을 한 번 더 이어요', 27: '새 선 위에서 다시 절반만 가요', 28: '왼쪽 높이부터 재 볼게요', 29: '오른쪽 높이와 비교해 봐요', 32: '세 번 모두 절반씩 갔어요', 33: '이번엔 네 등분한 첫 번째', 34: '왼쪽은 출발점부터 올라가요', 35: '오른쪽은 꼭대기부터 내려와요', 36: '파란 두 점 사이도 같은 비율', 37: '같은 비율로 함께 움직이면?', 38: '빨간 점의 자취가 휘어져요', 39: '보조선만 지워 볼게요', 40: '점 셋으로 곡선 하나가 됐어요', 41: '꼭대기를 더 높이면?', 42: '선과 꼭대기 사이가 비어요', 43: '지나지 않아도 모양이 바뀌죠', 44: '선을 당기는 조절점이에요', 45: '세 점을 일렬로 놓으면?', 48: '가운데 두 점을 엇갈리게 놓아요', 49: '선분을 세어 봐요', 50: '선분마다 한 점씩 찍어요', 51: '파란 점들을 이어 두 점을 찍어요', 52: '마지막 두 점 사이에 한 점', 53: '빨간 점을 따라가 봐요', 54: '휘는 방향이 한 번 바뀌어요', 55: '네 점으로 그린 곡선이에요', 58: '양 끝의 흰 점은 고정해요', 59: '왼쪽 조절점만 옮겨요', 60: '왼쪽 끝에서 출발하는 방향은?', 61: '각진 지붕을 둥글게 잇죠', 62: '둥근 글자를 확대해 봐요', 63: '안팎의 선을 따로 그려요', 64: '두 테두리 사이만 채워요', 65: '그림의 윤곽도 마찬가지예요', 66: '점을 누르고 끌어 봐요', 67: '손잡이가 선을 당겨요', 68: '두 차가 갈 길은 같아요', 69: '도중에 나란히 달릴까요?', 70: '오른쪽으로 갈수록 시간이 흘러요', 71: '위로 갈수록 멀리 간 거예요', 72: '전체 시간의 4분의 1이 지나면?', 73: '파란 차의 앞끝을 보세요', 74: '빨간 차는 어디까지 왔죠?', 75: '빨간 차가 속도를 내요', 76: '끝에서는 다시 느려져요', 77: '두 차가 동시에 도착해요'}
assert set(instructions)==set(VIEWS)

def notes(s):
 i=s['id']
 if i<=6:return '자동차 옆모습','앞유리와 지붕'
 if i<=8:return '르노','피에르 베지에'
 if i<=12:return '슬라이더','베지에 곡선' if i==12 else '휘어진 길'
 if i<=18:return '두 점 사이' if i!=18 else '선형 보간','절반' if i==15 else '직선'
 if i<=22:return '직선 두 개','꺾이는 곳'
 if i<=27:return '왼쪽에서 시작','절반씩 이동'
 if i<=29:return '꼭대기  8칸','빨간 점  4칸' if i==29 else '기준선부터'
 if i<=36:return '각 선분에서','절반' if i==32 else '4분의 1'
 if i<=40:return '점 3개','이차 베지에' if i>=40 else '빨간 점의 길'
 if i<=45:return '꼭대기' if i<=43 else '조절점','높이 바꾸기' if i<45 else '한 줄로 정렬'
 if i<=49:return '점 4개','선분 3개'
 if i<=52:return '같은 비율로', {50:'파랑  3개',51:'민트  2개',52:'빨강  1개'}[i]
 if i<=55:return '점 4개','삼차 베지에' if i==55 else '휘는 방향'
 if i<=60:return '양 끝 고정','노란 선의 방향'
 if i==61:return '직선  두 개','곡선  한 개'
 if i<=64:return '글자 윤곽','바깥과 안쪽'
 if i<=67:return '펜 도구','곡선 손잡이'
 if i<=69:return '같은 출발선','같은 도착선'
 if i<=71:return '가로  시간','세로  거리' if i==71 else '왼쪽부터'
 if i==72:return '가로  시간','세로  거리'
 def fmt(value):
  return f'{value:.1f}'.removesuffix('.0')
 return '파랑  '+fmt(s['linear'])+'칸','빨강  '+fmt(s['curved'])+'칸'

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
