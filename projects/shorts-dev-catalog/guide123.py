"""Two-camera inspection cards. Labels and marks are only for the 375 px study."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import checks123 as qa
import score123 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK,PAPER,GOLD,MINT,RED = '#0a1c29','#fff3d9','#ffd25d','#70f7cd','#ff755c'
KEYS = ((5,30),(9,60),(13,60),(17,60),(19,60),(23,60),(28,60),(29,60),
        (32,30),(35,60),(38,60),(40,30),(41,60),(42,9),(42,10),(42,11),
        (42,60),(43,60),(44,30),(45,60),(46,59),(46,60),(47,1),(48,60),
        (49,60),(50,60),(51,60),(52,60),(54,60),(55,60),(56,60),(57,60),
        (59,60),(65,60),(67,60),(68,60))


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def labels(s):
    i,v,t = s['id'],s['view'],s['tick']
    if v==1:
        return '청소 로봇에서 충전기까지', {5:'둥근 몸체와 회전 솔',6:'나무 상자 두 줄',7:'오른쪽의 노란 충전대'}[i]
    if v==2:
        return '14 × 8  =  112칸', f"이동 가능    {s['reveal']}칸" if i==8 else '전체 112칸에서 상자 20칸을 빼면 92칸'
    if v==3:
        title = f"에이 스타    ·    {s['seen']}번째 꺼낸 칸"
        return title,f"온 길 {s['g']}칸    +    남은 거리 추정 {s['h']}칸    =    {s['g']+s['h']}"
    if v==4:
        return '칸의 가운데를 따라가는 길',('상하좌우 네 방향' if i<=15 else
              f"이동 {s['arc']/10:.1f} m    ·    모서리마다 90° 회전")
    if v==5:
        return '빨간 점선은 충전기까지 곧은 선',('몸통부터 닿습니다' if i==18 else
               '몸통이 닿을 때 중심은 벽에서 30 cm 앞')
    if v==6:
        return ('같은 바닥을 큰 조각으로 묶어요' if i<24 else '이 지도를 내비메시라고 불러요',
                '걸을 수 있는 넓이 92 m²' if i==21 else f"현재 {s['reveal']}조각    ·    전체 92 m²")
    if v==7:
        return '에이 스타가 꺼내서 살핀 곳', ('격자 65칸' if i==28 else
               '격자 65칸    →    이 지도에서는 5조각' if i==29 else f"서로 이어진 조각 {s['seen']}개")
    if v==8:
        return '노란 선은 조각 사이를 통과하는 문','같은 문을 지나는 지점은 바꿀 수 있어요'
    if v==9:
        return '문마다 한가운데를 지나는 길', f"가운데를 모두 찍으면 {score.LENGTH['middle']/10:.2f} m"
    if v in (10,11) or (i<=43 and v==12):
        if i==43:
            return '첫 문의 아래쪽 끝을 새 기준점으로', '첫 꺾임    ·    가로 3 m    세로 5 m'
        title = '첫 문을 지나는 방향' if v==10 else f"현재 단면    {s['section']/10:.3f} m    ·    두 번째 문    5 m"
        if s['state']=='closed':
            return title,'약 4.286 m를 지나면 공통 방향이 없어요'
        if s['state']=='touch':
            return title,'두 선이 만나요    ·    가능한 방향 한 개'
        if i<=37:
            return title,'첫 문의 두 끝을 출발점에 이어 봐요'
        gap = s['gap']*10
        return title,f'이 단면에서 남은 폭    {gap:.1f} cm'
    if v==12:
        return '새 기준점에서 다음 문을 봐요','앞 문 끝에 걸어 다시 당기는 퍼널 알고리즘'
    if v==13:
        clearance = 10*(s['distance']-3)
        lower = ('외곽에서 벽까지 %.1f cm'%clearance if clearance>.001 else
                 '외곽이 처음 닿은 위치' if clearance>=-.001 else '빗금은 몸통이 상자와 겹친 부분')
        return '점의 길을 몸통이 그대로 따라가면?',lower
    if v==14:
        return (('30 cm 반지름에 10 cm 여유를 더해요' if i<=50 else '중심이 들어갈 수 없는 영역'),
               ('노란 선은 반지름 30 cm' if i==49 else '남은 10 cm는 초록 선' if i==50 else
                f"상자에서 각 방향으로 {10*s['margin']:.0f} cm"))
    if v==15:
        return '안전한 문으로 다시 당긴 길',('새 경로    17.64 m' if i==53 else
               f"중심 거리 {s['distance']*10:.0f} cm    ·    몸통 여유 {(s['distance']-3)*10:.0f} cm")
    if v==16:
        if i<=57:
            return '파란색은 격자 길    ·    초록색은 안전 경로','격자 22 m' if i==56 else '22 m    →    17.64 m'
        return '좌우로 꺾은 각도의 크기를 더해요','격자 450°' if i==58 else '격자 450°    →    안전 경로 239.63°'
    if i<67:
        return '로봇에게 맞춘 길', {64:'먼저 지나갈 조각을 골라요',65:'몸통과 여유 폭을 남겨요',66:'좁혀 둔 통로 안에서 길을 펴요'}[i]
    return ('모서리에서 멈춘 뒤 돌아요' if i==67 else '감속과 회전을 나눈 이동 예시',
            f"이동 속도 {s['speed']/10:.2f} m/s    ·    회전 속도 {abs(s['rate']):.0f}°/s")


def annotate(tile,s,records):
    p = ImageDraw.Draw(tile)
    i = s['id']
    for j,lens in enumerate(records):
        def project(pos):
            x,y = qa.projected(lens,pos)
            return x,540*j+27+y
        def ring(pos,r,ink):
            x,y = project(pos)
            if r+2<x<1078-r and j*540+56+r<y<(j+1)*540-r-2:
                for size,color,weight in ((r+2,INK,8),(r,ink,4)):
                    p.ellipse((x-size,y-size,x+size,y+size),outline=color,width=weight)
        if s['view']==3 or i in (26,27,28,29,30):
            for o in s['items']:
                if o['kind']=='tile' and o['group']:
                    n = o['group']
                elif o['kind']=='node':
                    n = o['index']+1
                else:
                    continue
                x,y = project((o['x'],o['z']))
                if 26<x<1054 and j*540+80<y<(j+1)*540-24:
                    p.text((x,y),str(n),font=font(34),fill=PAPER,stroke_width=3,
                           stroke_fill=INK,anchor='mm')
        if i in (18,19,20,46,47,48,54,55) and lens['distance']<=4.001:
            ring(qa.xy(lens['wall']),11 if j else 8,RED if s['view'] in (5,13) else MINT)
        if i==43:
            ring((30,50),24,GOLD)
        if j==0 and s['view'] in (1,4,5,9,13,14,15,17):
            # A locator above the robot leaves the measured ring unchanged.
            x,y = project(qa.xy(lens['position']))
            if y>111:
                p.polygon([(x-13,y-46),(x+13,y-46),(x,y-25)],GOLD,outline=INK,width=2)


def panel(rgb,words,s,records):
    tile = Image.new('RGB',(1080,1080),INK)
    p = ImageDraw.Draw(tile)
    for j,text in enumerate(words):
        y = 540*j
        face = font(42)
        a,b,c,d = p.textbbox((0,0),text,font=face)
        if c-a>1040:
            raise ValueError(text)
        p.text((round(540-(a+c)/2),round(y+27-(b+d)/2)),text,fill=GOLD if j==0 else MINT,font=face)
        tile.paste(rgb.crop((0,y+27,1080,y+513)),(0,y+54))
    native = tile.resize((375,375),Image.Resampling.LANCZOS)
    annotate(tile,s,records)
    return native,tile.resize((375,375),Image.Resampling.LANCZOS)


def sheet(items):
    result = Image.new('RGB',(1125,402*((len(items)+2)//3)),INK)
    p = ImageDraw.Draw(result)
    for j,(frame,s,tile) in enumerate(items):
        x,y = 375*(j%3),402*(j//3)
        result.paste(tile,(x,y))
        p.text((x+14,y+375),f"{frame:03}       D{s['view']}       {s['id']} + {s['tick']}",
               fill=PAPER,font=font(17))
    return result
