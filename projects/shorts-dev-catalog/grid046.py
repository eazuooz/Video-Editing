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

import score046

def point(d,x,y,w):
    # Keep the centre of the tile available for a colour check in both masters.
    w=max(16,w)
    for lw,col in ((10,ink),(5,gold)):
        d.rectangle((x-w,y-w,x+w,y+w),outline=col,width=lw)
    d.polygon([(x-14,y-w-24),(x+14,y-w-24),(x,y-w-5)],fill=gold,outline=ink,width=2)

def grid(c,v,engine):
    i=c['id'];folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index];assert i==int(row['id'])
    im=plate(folder,index).copy();d=ImageDraw.Draw(im)
    p=score046.pose(i,int(row['tick']))
    demo=p['view'];tick=p['tick'];k=902/1080
    if p['focus']:
        x,y=[round(float(row[a])*k) for a in 'xy']
        point(d,x,y,round(int(row['size'])*k*.56)+3)
    if demo in (2,3,4,5,8):
        a,b={
          6:('꼬리 위쪽 선','확대해서 보기'),7:('가로 두 칸씩','아래로 한 칸씩'),8:('여기만 세 칸','한 칸이 더 있어요'),
          9:('위아래 두 칸','겹치는 자리'),10:('두꺼운 모서리','폭이 달라져요'),11:('한 칸 빼기','위쪽 돌기 제거'),
          12:('두 칸씩 연결','일정한 두께'),13:('굵기가 같다면','충분할까요?'),14:('한 점 옮기기','양 끝은 그대로'),
          15:('2 · 2 · 1 · 3 · 2','가로 길이가 불규칙'),16:('꺾이는 지점','세 번째 줄'),17:('계단 현상','불규칙한 간격'),
          18:('2 · 2 · 2 · 2 · 2','일정한 간격'),19:('둥근 등은?','직선에서 출발'),
          20:('4 → 3 → 2 → 1','가로 길이 줄이기'),21:('완만한 곡선','조금씩 짧게'),22:('귀 끝은 굵게','모양을 살려요'),
          24:('눈동자 확대','작은 얼굴과 비교'),25:('한 칸 이동','시선이 훌쩍'),26:('반 칸 이동은?','격자는 그대로'),
          27:('왼쪽 칸','조금 더 밝게'),28:('오른쪽 칸','조금 더 어둡게'),29:('도착','오른쪽으로 한 칸'),
          30:('사이에 한 장','밝기를 나눠요'),31:('격자는 고정','시선만 이동'),32:('서브픽셀','한 칸보다 작게'),
          44:('털의 그림자','두 색으로 그리기'),45:('어두운 빨강','밝은 주황'),46:('바로 옆에 두면','경계가 뚜렷해요'),
          47:('열여섯 칸에','밝은 점 네 개'),48:('여덟 개부터','열두 개까지'),
          49:('두 가지 색','비율만 달라요'),50:('멀리서 보면','중간색처럼 보여요'),51:('디더링','점을 섞어 표현')
        }[i]
        say(d,628,637,a,gold,45,492);say(d,628,724,b,white,37,492)
        if demo==8:
            say(d,451,91,'밝은 점의 개수',mint,35)
            for block in p['boards'][:5]:
                say(d,round(k*block['x']),443,str(block['colors'].count(0xff942f)),gold,42,76)
        if demo==2 and i in (8,9,10,11):
            point(d,round((265+(2-7.5)*23)*k),round((817-23)*k),18)
    if demo==6:
        say(d,451,36,'몸 전체를 한 칸 위로',gold,35)
        d.line((37,448,408,448),fill='#47627a',width=3)
        say(d,643,455,'발은 고정하고 가슴만',mint,34,405)
        d.line((60,797,390,797),fill=mint,width=4)
    if demo==7:
        say(d,451,831,'밝은 바탕' if i==43 and tick>=9 else ('원래 바탕' if i==39 and tick<9 else '어두운 바탕'),mint,35)
    if demo==9:
        say(d,451,831,'색과 윤곽을 함께 보세요' if i==55 else '작은 크기에서 확인',gold,37)
    return im
