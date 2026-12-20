"""Point-contact and linkage annotations. Only the phone guide gets annotations."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from math import hypot
import score125 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, GOLD, MINT, CORAL = '#091929','#f3fbff','#ffe068','#75f3da','#ff927d'


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    def tr(ko,en):
        return ko if lang=='ko' else en
    v,i,t=row['view'],row['id'],row['clock']
    q=score.expected(row)
    l=q['legs'][0]
    def cm(x):
        return f'{round(x,1):g} cm'
    if v==1:
        return (tr('자체 실험  ·  여섯 발 점검 로봇','Our six-legged inspection robot'),
                tr(f"위에서 본 발  ·  접지 {q['contacts']} / 6",f"Overhead  ·  {q['contacts']} of 6 feet planted"))
    if v==2:
        return tr('왼쪽 앞발을 따라가 보세요','Follow the front left foot'),tr('발끝과 바닥에 같은 점 찍기','Mark the toe and the floor')
    if v in (3,4):
        method=tr('관절 각도 고정','Hold the angles') if v==3 else tr('바닥에 발 고정','Plant the foot')
        return (method+tr('    몸통 이동 ','    Body travel ')+cm(q['body'][0]),
                tr('바닥점에서 밀린 거리  ','Toe slip from the mark  ')+cm(q['slip']))
    if v==5:
        return tr('몸통과 함께 움직이는 고리','The ring moves with the body'),tr('고리와 발끝 사이  ','Ring to toe  ')+cm(q['lag'])
    if v==6:
        return (tr('발이 12 cm 뒤처지면 출발','Lift when the foot lags by 12 cm'),
                tr('다음 발자리는 고리보다 12 cm 앞','Next foothold  ·  12 cm past the ring') if i>=23 else
                tr(f'{t}틱    차이 ',f'Tick {t}    Lag ')+cm(q['lag']))
    if v==7:
        return (tr('발을 옮기는 동안 몸통 이동  ','Body travel during the step  ')+cm(q['body'][0]-12),
                tr(f'{t}틱    고리와 발의 수평 거리  ',f'Tick {t}    Horizontal gap  ')+cm(abs(q['lag'])))
    if v==8:
        status=tr('여섯 발 접지','All feet down') if t<24 else (
            tr('A 출발','A lifts') if t==24 else tr('A 이동','A moves') if t<40 else
            tr('A 착지','A lands') if t==40 else tr('다음 차례 대기','Both groups down') if t<48 else
            tr('B 출발','B lifts') if t==48 else tr('B 이동','B moves') if t<64 else tr('B 착지','B lands'))
        return tr('세 발씩 번갈아 이동','Alternate groups of three'),tr(f'{t}틱    ',f'Tick {t}    ')+status
    if v==9:
        return (tr('발끝에서 거꾸로  ·  역운동학','From the toe back  ·  Inverse kinematics'),
                tr('같은 길이  ·  무릎 각도  ','Fixed lengths  ·  Knee angle  ')+f"{l['angle']:.1f}°")
    if v==10:
        return tr('왼쪽 앞다리 확대','Front left leg in detail'),tr('위 30 cm     아래 40 cm','Upper 30 cm     Lower 40 cm')
    if v==11:
        return tr('두 마디와 한 줄로 만든 삼각형','Two links and a line make a triangle'),tr('다리 뿌리에서 발끝까지  50 cm','Hip to toe  ·  50 cm')
    if v==12:
        return tr('코사인 법칙  ·  세 변에서 각도로','Law of cosines  ·  Sides to angles'),tr('30² + 40² = 50²     무릎은 90°','30² + 40² = 50²     Knee at 90°')
    if v==13:
        return (tr('같은 발 위치  ·  무릎의 두 후보','Same toe  ·  Two possible knees'),
                tr('낮은 쪽으로 접으면','The lower bend') if row['low'] else tr('위로 접는 쪽 선택','Choose the higher knee'))
    if v==14:
        return tr('8 cm 턱  ·  발끝을 직선으로 옮기면','8 cm step  ·  Try a straight line'),tr('모서리에서 6 cm  ·  2 cm 부족','At the edge  ·  6 cm high, 2 cm short')
    if v==15:
        return (tr('먼저 들고  ·  넘은 다음 착지','Lift first, cross, then land'),
                tr('최고 20 cm  ·  턱 위 여유 12 cm','Peak 20 cm  ·  12 cm above the step'))
    if v==16:
        return (tr('몸통을 목표 쪽으로 옮기면','Bring the body closer') if i==59 else tr('목표 80 cm  ·  최대 길이 70 cm','Target 80 cm  ·  Reach 70 cm'),
                tr('목표까지 ','Target ')+cm(l['requested'])+(
                    tr('    부족한 길이 ','    Short by ')+cm(l['miss']) if l['miss'] else tr('    발끝 도착','    Toe reaches the mark')))
    return (tr('다음 발자리부터 정하는 보행','Choose the next foothold first'),
            tr(f"{t}틱    접지 {q['contacts']} / 6",f"Tick {t}    {q['contacts']} of 6 feet planted"))


def text(d,x,y,s,color=WHITE,size=36,room=845,chip=True):
    face = font(size)
    box = d.textbbox((x,y),s,font=face,anchor='mm')
    if box[2]-box[0]>room or min(box[0],box[1])<6 or max(box[2],box[3])>978:
        raise ValueError(('Clipped phone text',s,box))
    if chip:
        d.rounded_rectangle((box[0]-9,box[1]-6,box[2]+9,box[3]+6),8,fill=INK)
    d.text((x,y),s,font=face,anchor='mm',fill=color)


def dashed(d,a,b,color):
    count=max(1,round(hypot(b[0]-a[0],b[1]-a[1])/21))
    def point(t):
        return tuple(u+(w-u)*t/count for u,w in zip(a,b))
    for j in range(count):
        line=[point(j),point(j+.62)]
        d.line(line,fill=INK,width=8)
        d.line(line,fill=color,width=4)


def panel(rgb,row,logs,lang='ko'):
    if rgb.size!=(1080,1080) or len(logs)!=2:
        raise ValueError('Expected two walker panels')
    v,t=row['view'],row['clock']
    out=Image.new('RGB',(984,984),INK)
    d=ImageDraw.Draw(out)
    for j,head in enumerate(titles(row,lang)):
        log=logs[j]
        if (log['panel'],log['id'],log['tick'],log['clock'])!=(j,row['id'],row['tick'],t):
            raise ValueError('Wrong pose')
        y=60+j*492
        out.paste(rgb.crop((0,j*540,1080,j*540+540)).resize((864,432),Image.Resampling.LANCZOS),(60,y))
        text(d,492,y-32,head,WHITE,36,845,False)
    def xy(k,j=1):
        a,b=logs[j]['marks'][2*k:2*k+2]
        return 60+.8*a,60+492*j+.8*b
    def ring(pt,r,c,solid=False):
        x,y=pt
        d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),outline=INK,width=8)
        d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=4,fill=c if solid else None)
    a,k,f,target,mark,ringpt,end,other,edge,cross,up,over,down=[xy(n) for n in range(13)]
    q=logs[1]['state']
    if v in (1,8,17):
        for n,leg in enumerate(q['legs']):
            pt=xy(13+n)
            color=GOLD if n<3 else MINT
            ring(pt,21,color)
            if not leg['contact']:
                ring(pt,10,WHITE,True)
            if v==8:
                text(d,pt[0]+52,pt[1],'A' if n<3 else 'B',color,34,50)
        if v==17:
            ring(ringpt,28,MINT)
            if t>=24:
                ring(end,13,WHITE)
        return out
    ring(xy(2,0),16,GOLD)
    if v<=7:
        if v>=5:
            ring(ringpt,35,MINT)
        if v in (6,7) and t>=24:
            ring(end,23,GOLD)
        ring(mark,19,WHITE)
        ring(f,10,GOLD,True)
        if v in (3,4,5,6,7):
            source=mark if v<7 else ringpt
            destination=ringpt if v in (5,6) else f
            for pt in (source,destination):
                dashed(d,(pt[0],pt[1]+26),(pt[0],933),WHITE)
            d.line((source[0],933,destination[0],933),fill=INK,width=12)
            d.line((source[0],933,destination[0],933),fill=GOLD,width=6)
            for pt in (source,destination):
                d.line((pt[0],921,pt[0],945),fill=GOLD,width=5)
        return out
    if v in (14,15):
        path=[mark,down] if v==14 else [mark,up,over,down]
        for start,stop in zip(path,path[1:]):
            dashed(d,start,stop,CORAL if v==14 else MINT)
        for pt in (mark,down):
            ring(pt,11,WHITE)
        c=CORAL if v==14 else MINT
        d.line((edge,cross),INK,13)
        d.line((edge,cross),c,7)
        for pt in (edge,cross):
            d.line((pt[0]-12,pt[1],pt[0]+12,pt[1]),c,width=6)
        text(d,776,(edge[1]+cross[1])/2,'-2 cm' if v==14 else '+12 cm',c,38,166)
        ring(f,10,GOLD,True)
        return out
    if v in (11,12):
        dashed(d,a,f,WHITE)
        text(d,321,805,'50 cm',WHITE,35,122)
    if v in (10,11,12):
        text(d,(a[0]+k[0])/2,a[1]-49,'30 cm',MINT,35,126)
        text(d,k[0]+111,(f[1]+k[1])/2,'40 cm',GOLD,35,126)
    if v==12:
        x,y=k
        d.line([(x-49,y),(x-49,y+49),(x,y+49)],WHITE,width=6)
        text(d,x+96,y,'90°',WHITE,38,100)
    if v==13:
        dashed(d,a,other,CORAL)
        dashed(d,other,f,CORAL)
        ring(other,14,CORAL)
        ring(k,32,MINT)
    if v==16:
        dashed(d,f,target,CORAL)
        ring(target,21,CORAL if q['legs'][0]['miss'] else MINT)
    ring(f,10,GOLD,True)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if not frames or cols<1 or any(f.size!=(984,984) for f in frames):
        raise ValueError('Expected 984 px inserts')
    result = Image.new('RGB',(375*cols,375*((len(frames)+cols-1)//cols)),INK)
    for i,f in enumerate(frames):
        result.paste(f.resize((375,375),Image.Resampling.LANCZOS),(i%cols*375,i//cols*375))
    return result
