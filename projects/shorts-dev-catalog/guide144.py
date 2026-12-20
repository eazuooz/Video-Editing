"""Episode 144. The same car in each lane. Labels never overlap the moving cars."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score144 as score

FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#081828'
WHITE='#fff9ed'
BLUE='#65dcff'
MINT='#80f5c8'
GOLD='#ffce67'
BAND=150


@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(FONT),n)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def words(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Unknown language')
    def tr(ko,en):
        return ko if lang=='ko' else en
    t,v,i=row['clock'],row['view'],row['id']
    top,ref,bottom=(score.centre(row,j) for j in range(3))
    f,_=score.road(row,1)
    sec=tr(f'실험 시계  {t}칸  ·  60칸이 1초',f'Tick {t}  ·  60 ticks per second')
    title=tr('같은 차를 세 줄에 놓고 비교','One car shown in three lanes')
    if v==1:
        return title,tr('위아래는 두 화면  ·  가운데는 기준','Two screens and a reference in the middle'),tr(
            '모형차 한 대  ·  길이 60cm','One 60 cm model car')
    if v==2:
        return tr('뒤에서 한 번 밀기','One bump from behind'),sec,(
            tr('충격 순간  ·  세 위치는 같음','At impact all positions still match') if t==12 else
            tr('위아래는 앞으로 갈 거리를 예상','The screens predict how far it will go'))
    if v==3:
        return tr('밀린 정도를 다르게 예상','Two estimates of one push'),sec,tr(
            '위는 더 멀리  ·  아래는 더 짧게','Top goes farther, bottom falls behind')
    if v==4:
        return tr('가운데에서 보낸 위치와 속도','Position and speed sent by the middle'),sec,(
            tr('두 화면에 도착  ·  0.2초 걸림','Both receive it after 0.2 seconds') if f['received'] else
            tr('보낸 값  0.40m  ·  초속 4m','Sent at 0.40 m  ·  4 m/s'))
    if v==5:
        return tr('받은 위치는 지나온 자리','The report shows a past position'),tr(
            '보낸 자리  0.40m  ·  지금  1.20m','Sent at 0.40 m  ·  Now at 1.20 m'),(
            tr('보내는 동안 80cm 전진','80 cm travelled in transit') if i==17 else
            tr('가운데 차 아래 눈금을 보세요','Look under the middle car'))
    if v==6:
        return tr('받은 위치를 지금까지 옮기면','Bring the report up to date'),tr(
            '초속 4m로 0.2초  ·  80cm 전진','4 m/s for 0.2 s adds 80 cm'),(
            tr('위는 60cm 앞  ·  아래는 60cm 뒤','Top 60 cm ahead  ·  Bottom 60 cm behind') if i==20 else
            tr('0.40m + 0.80m = 1.20m','0.40 m + 0.80 m = 1.20 m'))
    if v==7:
        return tr('받는 즉시 맞추기','Instant correction'),sec,(
            tr('한 장 사이에 50cm 뒤로','50 cm back in a single frame') if t==30 else
            tr('위 화면의 차 중심을 보세요','Watch the centre of the top car'))
    if v in (8,9):
        lead=tr('계산 먼저  ·  화면은 천천히','Correct the calculation, then the picture') if v==8 else tr(
            '움직이는 기준에 맞추는 위치 보간','Interpolate towards a moving position')
        if t<30:
            result=tr('곧 위치와 속도가 도착해요','The update is about to arrive')
        elif t==30:
            result=tr('계산은 둘 다 1.20m  ·  표시는 유지','Both compute 1.20 m, but keep their pictures')
        elif t==54:
            result=tr('0.4초 뒤  ·  모두 2.80m','After 0.4 s all three are at 2.80 m')
        else:
            cm=round(abs(top-ref)*100,1)
            result=tr(f'기준과의 차이  각각 {cm:g}cm',f'Each screen is {cm:g} cm from the reference')
        return lead,sec,result
    if v==10:
        return tr('같은 A 화면을 두 방식으로','Two ways to correct screen A'),sec,(
            tr('위는 50cm 뒤로  ·  아래는 10cm 앞으로','Top 50 cm back  ·  Bottom 10 cm forward') if t==30 else
            tr('위는 즉시  ·  아래는 0.4초에 걸쳐','Instant above  ·  Gradual over 0.4 s below'))
    if v==11:
        return tr('A 화면에 도착하는 시간만 변경','Only the delay changes for A'),tr(
            '위는 0.7초  ·  아래는 0.2초 지연','Delay  ·  0.7 s above and 0.2 s below'),(
            tr('늦게 받은 순간  ·  위가 1.60m 앞','On arrival the top is 1.60 m ahead') if t==60 else
            tr('위에는 아직 도착하지 않았어요','The top is still waiting'))
    if v==12:
        delta=score.state(2,65)['clients']['A']['displayX']-top
        return tr('0.7초 늦게 받아도 0.4초에 맞추면','A 0.7 s delay and a 0.4 s correction'),sec,(
            tr(f'위는 {100*delta:.1f}cm 뒤로  ·  기준은 전진',
               f'Top retreats {100*delta:.1f} cm as the reference advances') if t>65 else
            tr('위 화면의 중심을 지켜보세요','Follow the centre on top'))
    if v in (13,14):
        title=tr('A 두 화면 모두 0.7초 늦게 받음','Both copies of A get the same late update')
        desc=tr('보정 시간  ·  위 0.4초  /  아래 0.8초','Correction  ·  0.4 s above and 0.8 s below')
        if v==13:
            result=tr('아래는 계속 전진해요','The bottom keeps moving forward') if t>65 else tr(
                '아래만 보정 시간을 두 배로','Double the time on the bottom only')
        elif t<84:
            result=tr('위쪽이 먼저 기준에 가까워져요','The top closes the gap first')
        elif t==108:
            result=tr('이제 모두 6.40m','All three are now at 6.40 m')
        else:
            result=tr(f'아래는 아직 {100*(bottom-ref):.1f}cm 앞',
                      f'The bottom is still {100*(bottom-ref):.1f} cm ahead')
        return title,desc,result
    if 15<=v<=17:
        caption=tr('처음의 두 화면  ·  센서 통과는 언제?','Back to A and B  ·  When does it count?')
        if i<47:
            return caption,sec,tr('이제 차의 앞끝을 보세요','Now watch the front bumper')
        if t<34:
            reading=tr('센서 위치  2.30m  ·  통과 0회','Sensor at 2.30 m  ·  No crossing yet')
        elif t<42:
            reading=tr('맨 위만 지나 보임  ·  통과 0회','Only the top looks past  ·  Count 0')
        elif t<45:
            reading=tr('가운데가 닿아 불이 켜짐  ·  통과 1회','Middle reaches the line  ·  Count 1')
        else:
            reading=tr('아래도 지났지만 여전히 1회','Bottom is past too  ·  Count stays at 1')
        scale=tr(f'앞끝 기준  ·  - 남음  /  + 지남  ·  {t}칸',f'Bumper  ·  - short  /  + past  ·  Tick {t}')
        return caption,scale,reading
    return tr('벽에 닿을 때도 판정은 하나','One decision at the wall too'),sec,(
        tr('앞끝 8.30m  ·  속도 0','Front at 8.30 m  ·  Speed zero') if f['reference']['atWall'] else
        tr('벽까지 초속 4m로 전진','Moving at 4 m/s towards the wall'))


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-85,229,y+44


def local(row,lang):
    ko=lang=='ko'
    v,t=row['view'],row['clock']
    names=('화면 A','기준','화면 B') if ko else ('Screen A','Reference','Screen B')
    if v==10:
        names=('A 즉시','기준','A 보간') if ko else ('A snap','Reference','A blend')
    elif v in (11,12):
        names=('A 늦게','기준','A 먼저') if ko else ('A late','Reference','A earlier')
    elif v in (13,14):
        names=('A 0.4초','기준','A 0.8초') if ko else ('A 0.4 s','Reference','A 0.8 s')
    for j,y in enumerate(score.BASE):
        f,c=score.road(row,j)
        shade=(BLUE,MINT,GOLD)[j]
        x=score.centre(row,j)
        if v in (2,3):
            vx=c['simulationVx'] if c else f['reference']['vx']
            value=f'{vx:g} m/s'
        elif 47<=row['id']<=53:
            front=c['front'] if c else f['reference']['front']
            cm=round((front-score.MODEL['gateX'])*100,1)
            value=f'{cm:+.1f}cm' if cm else '0cm'
        elif 15<=v<=18:
            front=c['front'] if c else f['reference']['front']
            value=f'{front:.3f}m'
        else:
            value=f'{x:.2f}m'
        yield names[j],130,y-49,38,shade
        yield value,130,y+6,41,WHITE


@lru_cache(maxsize=2048)
def _fit(text,maximum,limit,height):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,36,-1):
        face=font(size)
        a,t,b,u=face.getbbox(text)
        if b-a<=limit and u-t<=height:
            return (a+b)//2,(t+u)//2,face
    raise ValueError(('Caption too wide',text))


def layout(row,lang='ko'):
    a,m,b=words(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,45,49,WHITE),(m,110,43,GOLD),(b,1005,51,MINT)):
        dx,dy,face=_fit(text,maxsize,976,60)
        result.append((text,540-dx,y-dy,face,color))
    for text,x,y,size,color in local(row,lang):
        dx,dy,face=_fit(text,size,183,52)
        result.append((text,x-dx,y-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need the square test track')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for box in plaques(row):
        draw.rounded_rectangle(box,radius=14,fill=INK,outline='#345671',width=3)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
