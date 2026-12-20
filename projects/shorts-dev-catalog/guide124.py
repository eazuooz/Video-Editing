"""Korean guide for the photographed machine. Locations and quantities follow the readback."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

import score124 as score


FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#091926'
WHITE='#fff8e5'
GOLD='#ffd178'
MINT='#6df2c7'
RED='#ff997f'
SKY='#75c3ff'
TITLES=('닿으면 맞을까?','거리 센서','서른 장으로 보기','겹친 표본','스위치 없이',
        '판정 시간 설정','한 번의 유효 통과','늦게 겹칠 때','속도 바꾸기','두 장의 위치',
        '두 장 사이 확대','정수 시각 검사','가느다란 중심선','원 전체의 경로',
        '표적 위치 열 곳','시간 밖의 접촉','시간과 두께')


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


def compact(n):
    return f'{n:.3f}'.rstrip('0').rstrip('.')


def explanation(s,row):
    v,i=s['view'],s['id']
    r=row['result']
    x,_,target,_,d,gap=r['metrics']
    t=s['timeMilli']/1000
    if v==1:
        return '두 원의 위치와 판정 시간','두 조건을 따로 확인해요'
    if v==2:
        return '노란 원 3 cm  ·  파란 원 2 cm',f'중심 거리 {d:.2f} cm   {"≤" if gap<=0 else ">"}   5 cm'
    if v==3:
        return '0번부터 29번까지  ·  60 Hz',f'{compact(t)}번   노란 원의 위치 {compact(x)} cm'
    if v==4:
        return ('11번에 처음 겹쳐요' if i==12 else f"11~18번   {r['masks'][0].bit_count()}장",f'현재 {compact(t)}번')
    if v==5:
        return '겹침 신호만 연결', '시간 제한이 없어요'
    if v==6:
        return '12번부터 켜고 18번에 꺼요','12 ≤ 시각 < 18'
    if v==7:
        return (f"겹침 {r['masks'][0].bit_count()}장 중 유효한 표본 {r['masks'][1].bit_count()}장",
                f"통과 기록  {r['passCount']}건" if i>=23 else '같이 켜진 칸은 12~17번')
    if v==8:
        return (f'표적 중심  +{compact(target)} cm','18번에 종료  ·  18.5에 첫 접촉' if i>25 else '노란 원은 같은 속도예요')
    if v==9:
        return ('표적을 가운데로' if i==30 else '한 틱에 1 cm → 16 cm','14번과 15번은 모두 판정 시간 안')
    if v==10:
        return f'노란 원의 위치  {compact(x)} cm',f'중심 거리 {d:.2f} cm > 5 cm'
    if v==11:
        start,end,_=r['contact']
        return (f'접촉  {compact(start)} ~ {compact(end)}틱',
                f'{compact(end-start)}틱 = 1/120초 ≈ {(end-start)*1000/60:.2f} ms' if i>=38 else f'중심 거리  {d:.2f} cm')
    if v==12:
        return '14번과 15번만 확인',f"두 장에서 잡힌 표본  {r['masks'][1].bit_count()}개"
    if v==13:
        return '중심선에서 표적 중심까지 3 cm','표적 반지름은 2 cm라서 1 cm 차이'
    if v==14:
        return '반지름 3 cm인 원의 경로','중심이 −4 cm부터 +4 cm 사이면 접촉'
    if v==15:
        hits=[sum(row['columns'][k:k+10]) for k in (0,10,20)]
        if i<=50:
            return '간격 1.6 cm  ·  한 틱에 16 cm',f"{s['trial']+1}번째 표적  {compact(target)} cm"
        return (f'정수 시각 {hits[0]}회   중심선 {hits[1]}회',
                f'원 전체 경로 {hits[2]}회 / 10회' if i>=52 else '같은 열 위치를 하나씩 대조해요')
    if v==16:
        return '18번에 꺼진 뒤 18.5에 닿아요','늦은 접촉은 판정 시간 밖이에요'
    return '먼저 12번부터 18번 직전까지',('반지름을 포함해 한 번 검출' if i>=60 else '시간 안의 경로만 확인해요')


def annotate(image,s,row):
    if image.size!=(1080,1080):
        raise ValueError('Expected a square rail pilot')
    im=image.convert('RGB')
    d=ImageDraw.Draw(im)
    i,v=s['id'],s['view']
    label(d,121,44,'자체 실험',GOLD,37,195)
    label(d,527,44,TITLES[v-1],WHITE,46,559)
    label(d,920,44,f"{compact(s['timeMilli']/1000)}틱",SKY,38,261)
    for k,(term,col) in enumerate(zip(('겹침','시간','판정'),(GOLD,MINT,RED))):
        label(d,995,score.LAMP_Y[k],term,col if row['result']['lamps'][k] else WHITE,37,110)
    for k,m in enumerate(row['meters']):
        hx,hy,hr,bx,by,br=m['observed']
        if v==2:
            if i>=6:
                d.line((hx,hy,hx,hy+hr),fill=INK,width=5)
                label(d,hx,hy+hr+28,'3 cm',GOLD,35,125)
            if i>=7:
                d.line((bx,by,bx+br,by),fill=INK,width=5)
                label(d,bx+br+71,by,'2 cm',SKY,35,125)
        if v in (10,11):
            d.line((hx,hy,bx,by),fill=INK,width=8)
            d.line((hx,hy,bx,by),fill=WHITE,width=3)
            for x,y in ((hx,hy),(bx,by)):
                d.ellipse((x-7,y-7,x+7,y+7),fill=INK,outline=WHITE,width=2)
            if i==35:
                x,y=score.project(s,0,-8,0)
                d.ellipse((x-hr,y-hr,x+hr,y+hr),outline=GOLD,width=4)
                label(d,x,y,'14',GOLD,41,103)
                label(d,hx,hy+48,'15',INK,41,103)
        if v==13 and i>=43:
            d.line((bx,by+br,bx,hy),fill=WHITE,width=4)
            d.line((bx-9,by+br,bx+9,by+br),fill=WHITE,width=3)
            d.line((bx-9,hy,bx+9,hy),fill=WHITE,width=3)
            label(d,bx+85,hy-16,'1 cm',WHITE,33,121)
        if v==16:
            label(d,270+540*k,446,'처음부터 전부' if k==0 else '판정 시간만',GOLD if k==0 else MINT,37,495)
            label(d,270+540*k,681,'검출' if m['pass'] else '미검출',RED if m['pass'] else WHITE,36,440)
            d.line((540,407,540,725),fill=INK,width=8)
    if v==15:
        for k in range(10):
            label(d,257+80*k,749,str(k+1),WHITE,29,60,27)
        for k,term in enumerate(('정수 시각','중심선','원 전체')):
            label(d,115,784+51*k,term,WHITE,34,205)
    elif 9<=v<=14 or v==17:
        for x,time in ((217,'14'),(407,'14.25'),(597,'14.5'),(787,'14.75'),(977,'15')):
            label(d,x,750,time,WHITE,30,157,28)
        for y,term in ((789,'시간'),(852,'접촉')):
            label(d,103,y,term,WHITE,35,170)
    else:
        for j in (0,11,18,29):
            label(d,212+28*j,745,str(j),WHITE,30,72,28)
        for k,term in enumerate(('겹침','시간','유효') if v>=6 else ('겹침',)):
            label(d,102,789+40*k,term,WHITE,33,165)
    for k,line in enumerate(explanation(s,row)):
        label(d,540,947+77*k,line,WHITE if k==0 else MINT,46,1028)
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
