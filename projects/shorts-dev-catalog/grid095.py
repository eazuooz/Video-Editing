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
 out=[]
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:
  for row in csv.DictReader(fp):
   n=int(row['frame'])
   if len(out)==n:out.append([])
   out[n].append(row)
 return out

@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


def tag(d,x,y,s,color=white,n=33,w=370):
 f=face(n)
 a,b,r,t=d.textbbox((0,0),s,font=f)
 k=(r-a)//2+14
 d.rounded_rectangle((x-k,y-n//2-9,x+k,y+n//2+9),12,fill=ink)
 say(d,x,y,s,color,n,w)



from score095 import VIEWS,SCENES,TICKS,pose,project

titles=dict(zip(sorted(VIEWS),['가려진 점 하나', '가려진 점 하나', '같은 도로 두 장', '색부터 하나씩', '구역을 하나씩', '완성된 그림 비교', '완성된 그림 비교', '차가 덮을 한 점', '실험용 그림', '실험용 그림', '네모 세 장', '네모를 자르면', '네모를 자르면', '회색 조각 하나', '회색 조각 하나', '첫 번째 실험', '첫 번째 실험', '도로', '흰 선', '차', '한 점에 세 번', '앞의 두 색은 어디로?', '전기를 쓰는 두 일', '전기를 쓰는 두 일', '칩의 경계', '작은 작업 공간', '작은 작업 공간', '칩 안의 자리', '큰 그림을 나누자', '큰 그림을 나누자', '가운데 걸친 차', '차의 삼각형 한 조각', '조각 번호 5', '조각 번호 5', '왼쪽 위 구역', '필요한 조각만', '작업 공간 안에서', '작업 공간 안에서', '바깥 기록은 아직 0', '열여섯 점 완성', '첫 구역 내보내기', '다음 구역으로', '다음 구역으로', '네 구역 연결', '타일 렌더링', '처음 방식은?', '처음 방식은?', '모두 더하면', '바깥에는 한 번씩', '전력은 얼마나 줄까?', '전력은 얼마나 줄까?', '도로 그림도 남기면?', '도로 그림도 남기면?', '두 장을 보내면', '두 장을 보내면', '기록이 더 늘었다', '기록이 더 늘었다', '차가 비키면', '압축이 있다면?', '압축이 있다면?', '같은 최종 그림', '같은 최종 그림', '처음의 한 점으로', '처음의 한 점으로'],strict=True))
notes=dict(zip(sorted(VIEWS),['흰 선 자리에 파란 차', '색을 전부 저장해야 할까', '처음 조건은 같다', '먼저 한 색을 전부 칠한다', '구역이 끝나면 옆으로', '같은 위치의 색이 같다', '바뀐 건 저장한 횟수', '흰색에서 파란색으로', '가로 여덟 점', '세로 여덟 점', '도로와 차선과 차', '노란 선으로 나눈다', '세 장에서 여섯 조각', '점의 중심을 본다', '조각 하나가 여러 점을 덮는다', '입력된 색을 매번', '바깥에 기록한다', '고른 점에 회색 한 번', '같은 점에 흰색 한 번 더', '같은 점에 파란색 한 번 더', '회색 → 흰색 → 파란색', '파란색에 가려진다', '색을 정하고', '다른 곳으로 옮긴다', '칩 바깥까지 색을 옮긴다', '예순네 점을 담으려면', '열여섯 자리로는 부족하다', '네 줄에 네 점씩', '가로와 세로를 반으로', '열여섯 점씩 네 구역', '네 구역 모두 차를 그린다', '중심을 덮는 점부터 찾는다', '닿는 구역의 목록에', '같은 번호를 넣는다', '첫 구역을 크게 보면', '목록의 순서대로 그린다', '회색을 흰색으로', '다시 파란색으로', '색을 바꿔도 보내지 않는다', '마지막 색이 정해졌다', '표시한 점은 파랑 한 번', '작업 공간을 비워서', '다음 열여섯 점을 채운다', '자리에 맞게 모은다', '한 구역씩 완성하는 방법', '회색 도로에 예순네 번', '흰 선과 차에 열여섯 번씩', '64 + 16 + 16', '16 × 4', '색을 적는 횟수만 셌다', '목록을 만드는 일도 있다', '차를 얹기 전의 길을', '별도로 저장하는 실험', '차선이 보이는 그림', '차가 덮은 그림', '예순네 번을 두 번', '64 + 64', '가려졌던 흰 선이 드러난다', '같은 값이 이어지는 부분', '실제 전송량은 달라진다', '칠한 횟수와', '밖에 쓴 횟수는 다르다', '안에서 세 번 칠해도', '밖에는 마지막 파란색만'],strict=True))
scale=902/1080
small=780/1080


def line(d,points,col,w=7):
    d.line(points,fill=ink,width=w+5,joint='curve')
    d.line(points,fill=col,width=w,joint='curve')


def ring(d,xy,col,r=17):
    x,y=xy
    assert r+3<x<899-r and r+3<y<899-r,(xy,r)
    d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),outline=ink,width=11)
    d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=6)


def arrow(d,a,b,col):
    line(d,[a,b],col)
    alpha=math.atan2(b[1]-a[1],b[0]-a[0])
    line(d,[(b[0]-23*math.cos(alpha+.5),b[1]-23*math.sin(alpha+.5)),b,
            (b[0]-23*math.cos(alpha-.5),b[1]-23*math.sin(alpha-.5))],col)


def labels(s):
    v=s['view'];t=s['t'];n=s['count']
    if v<=5:return '색마다 기록','구역별 기록',('같다' if v==5 else '')
    if v==6:return '덮은 모습','지금','한 점'
    if v==41:return '처음','지금','한 점'
    if v<10:return '덧칠 순서','마지막 색','8 × 8'
    if v==10:return '조각 하나','덮인 점',f'{n}개'
    if v<=16:return '계산한 색','칩 밖의 색',f'{n}번'
    if v<=18:return '칩 안','칩 밖',('계산' if not s['route'] else '전송')
    if v<=20:return '전체 64점','칩 안 16점','부족' if v==19 else '4 × 4'
    if v<=22:return '한 장의 그림','구역 넷','4개'
    if v<=24:return '5번 조각','닿은 구역','3곳'
    if v<27:return '칩 안 16점','전체 위치','확대'
    if v<=32:return '칩 안','칩 밖 합계',f'{n}번'
    if v==33:return '그림 전체','구역별 완성','타일'
    if v<=36:return '목표 그림','바깥 기록',f'{n}번'
    if v==37:return '조각 하나','구역 목록','추가'
    if v<=40:return '중간 그림','바깥 기록' if n<=64 else '완성 그림',f'{n}번'
    if v==42:return '되풀이된 색','완성 그림','압축'
    if v==43:return '칠하기 96회','기록 64회','비교'
    return '칩 안의 점','칩 밖의 점',f'{n}번'

def annotate(d,s,j,pt,loc):
    v=s['view'];t=s['t'];a,b,c=(pt(x) for x in 'pqr')
    if not j:
        if s['street']:
            if v==2:
                for x in (-3.6,3.6):ring(d,loc((x,1.3,0)),gold,33)
            elif v in (1,6,41,44):
                ring(d,loc((0,.85,-.35)),gold,23)
        elif v==9:
            tag(d,733,210,'3 × 2',gold,35,160)
            tag(d,733,275,'6조각',white,34,164)
        elif v==26:
            tag(d,730,186,'조각 번호',mint,32,170)
            tag(d,730,252,'1  2  3',white,34,160)
            tag(d,730,318,'4  5  6',white,34,160)
        elif v in (15,16):
            for k,(label,color) in enumerate(zip(['회색','흰색','파랑'],[white,white,cyan])):
                tag(d,728,334-78*k,label,color if k==2 or v==15 else '#96a7b9',32,158)
        elif 23<=v<=24:
            tag(d,748,152,'길  1 · 2',white,31,185)
            tag(d,748,222,'선  3 · 4',white,31,185)
            tag(d,748,292,'차  5 · 6',cyan,31,185)
            tag(d,748,362,'5번만',gold,31,155)
        return
    west,east,mid=labels(s)
    tag(d,230,493,west,mint,35,310)
    tag(d,672,493,east,gold,35,310)
    if mid:tag(d,451,612,mid,gold if v!=40 else orange,34,124)
    if v in (1,6,11,12,13,14,15,16,17,18,27,28,29,30,41,44):
        ring(d,a,mint,22 if len(s['west'])==16 else 16)
        if v!=17 or s['route']:
            ring(d,b,gold if s['east'][27] else orange,16)
    if 11<=v<=16 or v==44:
        tag(d,451,752,'한 점',mint,31,120)
    if v in (15,16):
        for k,color in enumerate(('#8b9aa3','#fffdf2','#248cff')):
            x=407+k*44
            d.rectangle((x-17,676-17,x+17,676+17),fill=color,outline=ink,width=3)
    if v in (4,21,22,23,24,25,32,33,36,37):
        for k in range(4):
            x=672+(69 if k%2 else -69)
            y=676+(69 if k>1 else -69)
            if v in (23,24,37):
                if k not in s['hit']:continue
                tag(d,x,y,'5',gold if k==s['tile'] else mint,32,55)
            elif s['tile']==k or v in (25,36):
                if v==25 and k!=0:continue
                d.rectangle((x-66,y-66,x+66,y+66),outline=gold,width=7)
            elif v in (21,22,33):
                tag(d,x,y,str(k+1),white,30,52)
    if v==42:
        x=110
        d.rectangle((x-14,544,x+14,545+int(263*min(1,t*2))),outline=mint,width=7)
    if v in (27,28,29):
        tag(d,451,676,'보류',orange,32,102)
    tag(d,451,861,notes[s['id']],white,34,818)

def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,902,451)).resize((780,390),Image.Resampling.LANCZOS),(61,58))
    im.paste(pic.crop((0,451,902,902)),(0,451))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    for j,(row,cam) in enumerate(zip(rows,(s['above'],s['below']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):
            return (x*scale,y*scale) if j else (x*small+61,y*small+58)
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        annotate(d,s,j,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
