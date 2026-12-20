"""Korean guide for the photographed machine. Locations and quantities follow the readback."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

import score121 as score


FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#091926'
WHITE='#fff8e5'
GOLD='#ffd178'
MINT='#6df2c7'
RED='#ff997f'
SKY='#75c3ff'
TITLES=('같은 보상 기회','가능한 공 전부 세기','세 홈을 돌아가며 채우기','다시 첫 홈으로',
        '마지막 두 공','파란 홈으로 가는 번호','한 번의 결과와 전체 경우',
        '가로 100칸 × 세로 100칸','같은 크기의 다섯 구역','시작 번호도 한 가지',
        '한 바퀴에 한 층','네 번째 층의 끝','첫 보상에 모인 번호','끝 보상에 모인 번호',
        '남는 공은 통으로','마지막 층을 다시 뽑기','마지막 바퀴 확인')


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def label(draw, x, y, value, colour=WHITE, size=44, width=1020, floor=33):
    for height in range(size,floor-1,-1):
        face=font(height)
        a,b,c,d=draw.textbbox((0,0),value,font=face)
        if c-a<=width:
            draw.text((round(x-(a+c)/2),round(y-(b+d)/2)),value,font=face,fill=colour)
            return
    raise ValueError(('Review number or line width',value,width))


def explanation(s,r):
    """Both levels of comparison are explicitly named when relative change is introduced."""
    v,i=s['view'],s['id']
    a,b,c=r['seated']
    sent=sum(1 for k in r['states'] if k==score.INSIDE)
    d=r['observed']
    count=d['accepted']
    if v==1:
        return ('세 홈의 크기는 같아요','파란 홈만 하나 부족해요' if i==6 else '각 보상의 목표는 1/3')
    if v==2:
        seen=r['states'].count(score.READY)
        return (f'통에서 나온 공  {seen}개', '공 하나가 뽑힐 확률  1/8' if i>=11 else '번호는 0부터' if i>=10 else '여덟 공을 모두 확인해요')
    if v in (3,4,5):
        if i<=13:
            return ('공의 번호를 따라가세요','아래 홈이 보상을 정해요')
        if i==17:
            return ('5 = 3 × 1 + 2','나머지 2는 세 번째 홈')
        if i==19:
            return ('아직 남은 공은 6번과 7번','두 공을 앞에서부터 놓아요')
        return (f'홈마다 들어간 공  {a} · {b} · {c}',f'놓은 공  {a+b+c} / 8')
    if v==6:
        return ('파란 홈은 2번과 5번' if i>=23 else '어떤 번호가 들어갔을까요?',
                f'{c} / {a+b+c} = 1 / 4' if i>=24 else '세 번째 홈을 보세요')
    if v==7:
        return ('한 번 뽑은 예는 3번','전체 여덟 공은  3 · 3 · 2' if i>=29 else '한 번으로는 알 수 없어요')
    if v==8:
        return ('100 × 100 = 10,000칸',f"{r['bands'][1]}칸 / 10,000칸 = 1%" if i==34 else '한 칸씩 나눠 볼게요')
    if v==9:
        return ('한 구역은 20줄 × 100칸','2,000칸 / 10,000칸 = 20%' if i>=36 else '다섯 구역의 크기가 같아요')
    if v==10:
        return ('0부터 32,767까지' if i>=38 else '이 실험의 번호 범위',
                '32,767 − 0 + 1 = 32,768개' if i>=39 else '첫 번호와 마지막 번호를 포함해요')
    if v==11:
        return (f'배치한 번호  {count:,}개',f'남은 번호  {32768-count:,}개' if i>=43 else '모든 번호의 기회는 같다고 가정해요')
    if v==12:
        extra=d['layers'][3]
        return (f'네 번째 층  {extra:,}칸',f'{extra//100}줄과 {extra%100}칸' if i==44 else '2,767번까지 네 층 · 2,768번부터 세 층')
    if v in (13,14):
        k=s['focus']
        n=d['groups'][k]
        actual=n/count
        if i in (50,53):
            delta=100*(5*actual-1)
            return (f'실제 {actual:.2%}   목표 20%',f'목표 대비  {delta:+.2f}%')
        return (f"2,000칸 × {n//2000}층 = {n:,}개",
                f"실제 확률  {n:,} / {count:,} ≈ {actual:.2%}" if i in (49,52) else '한 구역에 들어간 번호를 모두 세어요')
    if v==15:
        return (f'보상을 정하는 공  {a} · {b} · {c}',f'돌려놓은 공  {sent}개' if i>=57 else '6번과 7번의 통로를 바꿔요' if i==56 else '처음과 같은 여덟 공이에요')
    if v==16:
        if i<=61:
            return ('0번부터 29,999번까지 통과','30,000번부터 다시 뽑아요' if i>=60 else '마지막 층을 확인해요')
        if i==62:
            return (f"통과  {count:,}개",f"재추첨  {d['rejected']:,}개")
        return ('다섯 보상에 6,000개씩', '6,000 / 30,000 = 20%' if i==64 else '같은 높이의 세 층이에요')
    return ('작은 통은 두 바퀴 · 큰 통은 세 바퀴','통과한 마지막 바퀴가 모두 찼어요')


def annotate(image,s,r):
    """Paint guides over a copy. Keep native frames for inspection and later editing."""
    if image.size!=(1080,1080):
        raise ValueError('Expected square native pilot')
    im=image.convert('RGB')
    pen=ImageDraw.Draw(im)
    v,i=s['view'],s['id']
    label(pen,130,46,'자체 실험',GOLD,37,202)
    label(pen,640,46,TITLES[v-1],WHITE,48,780)
    line1,line2=explanation(s,r)
    label(pen,540,935,line1,WHITE,48,1010)
    label(pen,540,1018,line2,MINT,46,1004)
    if s['small']:
        for k,amount in enumerate(r['seated']):
            x=r['sockets'][k*2]
            value=('1/3' if i<=6 else str(k) if i<=13 else str(amount))
            label(pen,x,801 if v==17 else 816,value,INK,49 if v==17 else 43,98)
        if v==17:
            label(pen,847,341,'작은 통',GOLD,42,349)
            label(pen,847,395,'통과한 6개',WHITE,36,349)
        else:
            if i in (17,19,23,24,25,28,29,30,56,57):
                top,bottom=('한 번','3번') if v==7 else ('반환','6 · 7') if v==15 else ('남은 공','6 · 7') if i==19 else ('파란 홈','2 · 5') if v==6 else ('나머지','2')
                label(pen,130,515,top,SKY if v==6 else GOLD,38,193)
                label(pen,130,596,bottom,WHITE,52,193)
            if v==7:
                x,y=r['centres'][6:8]
                pen.line((170,615,x-73,y),fill=GOLD,width=5)
                pen.ellipse((x-60,y-60,x+60,y+60),outline=GOLD,width=6)
            if v==5 and i==19:
                for n in (6,7):
                    x,y=r['centres'][2*n:2*n+2]
                    pen.ellipse((x-49,y-49,x+49,y+49),outline=GOLD,width=5)
    if s['large']:
        d=r['observed']
        label(pen,347,141,'100칸' if v<=10 else f"{d['accepted']:,}개 배치",WHITE,39,605)
        if v==8:
            label(pen,866,552,'한 줄은 100칸',GOLD,39,382)
            label(pen,866,749,'한 줄의 일부',WHITE,34,379)
            if i==34:
                pen.rectangle((45,196,646,205),outline=GOLD,width=2)
                pen.line((647,201,675,201,675,545,693,545),fill=GOLD,width=4)
        elif v==10:
            label(pen,860,552,'번호 범위',GOLD,39,362)
            label(pen,715,733,'0',WHITE,40,105)
            label(pen,958,733,'32,767',WHITE,39,210)
        elif v==12:
            for k in range(2):
                x=781+164*k
                label(pen,x,328,f'{2767+k:,}',GOLD,40,150)
                label(pen,x,686,f"{r['edge'][k]}층",WHITE,44,155)
            pen.rectangle((430,352,476,375),outline='white',width=4)
            pen.line((477,363,676,363,708,403),fill=WHITE,width=4)
        elif v==16 and i in (60,61):
            for k,number in enumerate(score.TICKETS):
                y=300+177*k
                label(pen,857,y-75,f'{number:,}',WHITE,38,356)
                # Both branches use the exact boundary tested by Counter121.
                label(pen,852 if k==0 else 760,y+46 if k==0 else y+62,'통과' if k==0 else '재추첨',
                      MINT if k==0 else RED,35,160)
        elif v!=17:
            for k in range(5):
                value=r['bands'][k] if v==9 else d['groups'][k]
                label(pen,860,202+120*k,f"{value:,}"+('칸' if v==9 else '개'),
                      GOLD if s['focus']==k else WHITE,39,337)
            if s['focus']>=0:
                y=198+120*s['focus']
                pen.rectangle((42,y-3,650,y+122),outline='white',width=5)
    return im


def sheet(panels):
    out=Image.new('RGB',(1125,413*((len(panels)+2)//3)),INK)
    d=ImageDraw.Draw(out)
    for k,(serial,s,im) in enumerate(panels):
        x,y=k%3*375,k//3*413
        out.paste(im.resize((375,375),Image.Resampling.LANCZOS),(x,y))
        d.text((x+12,y+378),f"{serial:03}   D{s['view']}   {s['id']} + {s['tick']}",
               font=font(19),fill=WHITE)
    return out
