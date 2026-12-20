"""Reader's guide for the 126 festival floor. The camera images stay unmarked."""
from functools import lru_cache
from math import isfinite
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

import crowd126 as model
import score126 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, GOLD, MINT, CORAL = '#081928','#f6faff','#ffe36a','#70f1d5','#ff9281'


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


@lru_cache(1)
def _cmap():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def _timing(timing):
    if timing is None:
        return
    if set(timing)!={'both','hidden','paused'} or any(
            type(t) not in (int,float) or not isfinite(t) or t<=0 for t in timing.values()):
        raise ValueError('Expected three measured batch medians in milliseconds')


def titles(row,lang='ko',timing=None):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    _timing(timing)
    def tr(ko,en):
        return ko if lang=='ko' else en
    v,i,t,n = (row[k] for k in ('view','id','clock','step'))
    q = score.expected(row)
    count = q['drawn']
    if v==1:
        return (tr('자체 실험  ·  축제장 운반 로봇','Our festival delivery robots'),
                tr(f'64줄에 64대씩  ·  총 {count:,}대',f'64 rows of 64  ·  {count:,} robots'))
    if v==2:
        return (tr(f'그리기 끔  ·  화면에 {count}대',f'Drawing off  ·  {count} robots shown'),
                f"#2080    x {q['x']:,} mm    z {q['z']:,} mm")
    if v==3:
        return (tr(f'이동 끔  ·  계속 {count:,}대 표시',f'Motion off  ·  Still drawing {count:,}'),
                tr(f"위치 갱신 {q['updates']}회    #2080    x {q['x']:,} mm",
                   f"{q['updates']} updates    #2080    x {q['x']:,} mm"))
    if v==4:
        mode = 'hidden' if not row['draw'] else 'paused' if not row['move'] else 'both'
        condition = dict(both=tr('이동과 그리기 켬','Moving and drawing'),
                         hidden=tr('그리기만 끔','Drawing off'),
                         paused=tr('이동만 끔','Motion off'))[mode]
        caption = tr('한 장당 실측 대기','Timing pending') if timing is None else (
            f'{timing[mode]:.2f} ms' if timing[mode]>=.01 else '< 0.01 ms')
        return (condition+'    '+caption,
                tr('배치 측정  ·  두 시점 한 장의 중앙값','Batch median  ·  Both views per frame'))
    if v==5:
        return (tr('금색 2080번이 주변을 찾는다면','Gold robot 2080 looks for neighbours'),
                tr(f'나를 빼고 {count-1:,}대와 비교',f'Check all {count-1:,} other robots'))
    if v==6:
        return (tr('찾는 반경 1.5 m  ·  한 칸 폭 2 m','Search radius 1.5 m  ·  Cell width 2 m'),
                tr('산호색 칸은 한 칸 건너 반경 밖','The coral cell is out of range') if i>=23
                else tr('원을 걸치는 칸을 찾아보세요','Which cells touch the circle?'))
    if v==7:
        return (tr('내 칸과 주위 여덟 칸','Our square and its eight neighbours'),
                tr(f"후보 {q['candidates']}대",f"{q['candidates']} candidates")+
                (tr(f"    반경 안 민트색 {q['nearby']}대",f"    {q['nearby']} in range") if i==27 else ''))
    if v==8:
        group = row['phase']+1
        return (tr(f"{t}틱  ·  {group}조 {q['phaseSize']:,}대만 판단",
                   f"Tick {t}  ·  Group {group}  ·  {q['phaseSize']:,} searches"),
                tr(f"매번 {count:,}대 이동    #2080    x {q['x']:,} mm",
                   f"All {count:,} move    #2080    x {q['x']:,} mm"))
    if v==9:
        place = tr('반경 안','Inside') if q['current'] else tr('반경 밖','Outside')
        seen = tr('발견','Detected') if q['remembered'] else tr('아직 모름','Unseen')
        return (tr('급한 충돌은 따로 확인','Check urgent contacts separately') if i==33 else
                tr(f'{t}틱',f'Tick {t}')+'    '+place+'    '+seen,
                tr("경계 확대  ·  거리 ","Zoomed boundary  ·  ")+f"{q['distance']:,} mm"+
                (tr('    3틱 지연','    3 ticks late') if t==4 else ''))
    if v==10:
        return (tr('0번 로봇  ·  위치와 속도','Robot 0  ·  Position and velocity'),
                tr('정수 4개  ·  4바이트씩 총 16바이트','4 integers  ·  4 bytes each, 16 in all') if i==38
                else tr('위치 mm  ·  한 틱의 이동량 mm','Position in mm  ·  Motion in mm per tick'))
    if v==11:
        return (tr('0번 카드 한 장 요청  ·  16바이트','Ask for card 0  ·  16 bytes'),
                tr('캐시 라인  ·  한 쟁반에 64바이트','Cache line  ·  64 bytes on one tray') if i==42
                else tr(f"쟁반 {q['packed']}개 반입  ·  {q['packed']*model.LINE}바이트",
                        f"Trays fetched  {q['packed']}  ·  {q['packed']*model.LINE} bytes"))
    if v in (12,13):
        method = tr('흩어진 카드','Separate trays') if v==12 else tr('나란히 놓은 카드','Packed cards')
        fetched = q['scattered' if v==12 else 'packed']
        return (method+tr(f'  ·  {n}장 읽음',f'  ·  Cards read  {n}'),
                tr(f'쟁반 {fetched}개 반입    이미 있던 카드 {n-fetched}장',
                   f'Trays fetched  {fetched}    Hits  {n-fetched}'))
    if v==14:
        return (tr(f'{n:,}대 갱신  ·  도착 위치 모두 일치',f'{n:,} updated  ·  All positions match')
                if i==51 and q['same'] else tr(f'{n:,} / {count:,}대 순서대로 갱신',f'In order  ·  {n:,} of {count:,} robots'),
                tr(f"반입 횟수    흩어짐 {q['scattered']:,}    연속 {q['packed']:,}",
                   f"Trays    Scattered {q['scattered']:,}    Packed {q['packed']:,}"))
    if v==15:
        return (tr('카드는 그대로  ·  네 장 간격으로 읽기','Packed cards  ·  Read every fourth'),
                tr('아직 읽기 전','Start on the first tray') if not n else
                tr(f"{q['action']}번 카드    쟁반 {q['strided']:,}개 반입",
                   f"Card {q['action']}    Trays fetched  {q['strided']:,}"))
    if v==16:
        status = (tr('빈 작업대','Empty desk') if not n else
                  tr('첫 쟁반 있음','Tray 0 here') if q['first'] else tr('첫 쟁반 없음','Tray 0 gone'))
        return (tr(f"작업대 {q['resident']} / {model.CAPACITY}    ",f"Desk {q['resident']} / {model.CAPACITY}    ")+status,
                tr(f"네 장 간격  ·  누적 반입 {q['strided']:,}회",
                   f"Every fourth card  ·  {q['strided']:,} fetches"))
    if v==17:
        return (tr(f'그리기는 여전히 {count:,}대',f'Still drawing {count:,} robots'),
                tr(f"반입 {q['scattered']:,}회에서 {q['packed']:,}회로",
                   f"Fetches fall from {q['scattered']:,} to {q['packed']:,}") if i==58 else
                tr('반입 횟수만으로 속도는 몰라요','Fetch count alone can’t tell us speed'))
    return (tr(f'같은 {count:,}대  ·  먼저 시간 재기',f'Same {count:,} robots  ·  Measure first'),
            tr('함께 읽는 카드를 같은 쟁반에','Keep cards you read together close'))


def _label(draw,x,y,value,color=WHITE,size=36,room=830,chip=False,bounds=None):
    if any(ord(ch) not in _cmap() for ch in value):
        raise ValueError(('Missing font glyph',value))
    face = font(size)
    x,y = round(x),round(y)
    box = draw.textbbox((x,y),value,font=face,anchor='mm')
    left,top,right,bottom = bounds or (60,0,924,984)
    px,py = (8,5) if chip else (0,0)
    rect = box[0]-px,box[1]-py,box[2]+px,box[3]+py
    if (box[2]-box[0]>room or rect[0]<left or rect[1]<top
            or rect[2]>right or rect[3]>bottom):
        raise ValueError(('Clipped phone label',value,rect))
    if chip:
        draw.rounded_rectangle(rect,8,fill=INK)
    draw.text((x,y),value,fill=color,font=face,anchor='mm')
    return rect


def panel(rgb,row,logs,lang='ko',timing=None):
    """Bind each caption and mark to its own synchronized trace before drawing."""
    if rgb.size!=(1080,1080) or len(logs)!=2:
        raise ValueError('Expected two views in one 1080 square')
    q = score.expected(row)
    for j,r in enumerate(logs):
        if (r['panel']!=j or any(row[k]!=r[k] for k in ('id','view','tick','clock'))
                or r['state']!=q or any(type(n)!=int for n in r['state'].values())):
            raise ValueError('Wrong crowd measurement')
        marks = r['marks']
        if len(marks)!=8 or not all(type(n) in (int,float) and isfinite(n) for n in marks):
            raise ValueError('Expected four projected points')
    out = Image.new('RGB',(984,984),INK)
    d = ImageDraw.Draw(out)
    for j,head in enumerate(titles(row,lang,timing)):
        y = j*492+60
        view = rgb.crop((0,j*540,1080,j*540+540))
        out.paste(view.resize((864,432),Image.Resampling.LANCZOS),(60,y))
        _label(d,492,y-32,head,bounds=(60,y-59,924,y-2))

    def point(j,k):
        a,b = logs[j]['marks'][k*2:k*2+2]
        if not (0<=a<=1080 and 0<=b<=540):
            raise ValueError('Marker is outside its panel')
        return 60+.8*a,60+j*492+.8*b

    occupied = []
    def chip(j,x,y,value,color=WHITE,size=34,room=260):
        rect = _label(d,x,y,value,color,size,room,True,(68,68+j*492,916,484+j*492))
        for a,b,c,e in occupied:
            if not (c+4<=rect[0] or rect[2]+4<=a or e+4<=rect[1] or rect[3]+4<=b):
                raise ValueError(('Overlapping labels',value))
        occupied.append(rect)

    v = row['view']
    if v==2:
        # No proxy robots when drawing is off. Only annotate the update counter.
        name = '누적 위치 갱신' if lang=='ko' else 'Position updates'
        chip(1,492,749,f"{name}    {q['updates']:,}",MINT,42,700)
        end = 180+624*q['updates']/(score.CLOCK[9][1]*model.COUNT)
        d.rounded_rectangle((176,796,808,821),9,fill=INK)
        if end>180:
            d.rectangle((180,801,end,816),fill=MINT)
    elif v==9:
        # Both points share a ruler. Separate vertically even at a 2 mm gap.
        for k,(name,dy,color) in enumerate((('1,500 mm',-90,WHITE),
                                            (f"{q['distance']:,} mm",90,MINT if q['current'] else CORAL))):
            x,y = point(1,k)
            d.line((x,y+dy*.2,x,y+dy*.8),INK,width=9)
            d.line((x,y+dy*.2,x,y+dy*.8),color,width=5)
            chip(1,x,y+dy,name,color)
    elif v in (10,11,12,13,15,16,17,18):
        colors = (MINT,GOLD,CORAL,'#d8b8ff')
        for k,color in enumerate(colors):
            if v not in (17,18):
                x,y = point(0,k)
                chip(0,x,y-48,str(k),color)
            if v==16:
                continue
            x,y = point(1,k)
            if v==10:
                if k<row['step']:
                    value = model.fleet(1)[0][k]
                    field = ('x','z','dx','dz')[k]
                    chip(1,x,y,f'{field} {value}',WHITE,34)
            else:
                chip(1,x,y,str(k),color)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if (type(cols)!=int or cols<1 or not frames
            or any(f.size!=(984,984) for f in frames)):
        raise ValueError('Expected square 984 px inserts and a positive column count')
    w = 375
    inset = round(w*984/1080)
    margin = (w-inset)//2
    result = Image.new('RGB',(w*cols,w*((len(frames)+cols-1)//cols)),INK)
    for i,f in enumerate(frames):
        tile = f.resize((inset,inset),Image.Resampling.LANCZOS)
        result.paste(tile,(i%cols*w+margin,i//cols*w+margin))
    return result
