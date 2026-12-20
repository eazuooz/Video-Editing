"""375-pixel review guide. All pointers attach to native Unity panel coordinates."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from score114 import state, camera

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, PAPER, GOLD, MINT, PINK = '#091929','#f3fbff','#ffd15c','#83f6e6','#ff93a1'


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def number(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.').replace('-','−')


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    q = state(row)
    i,v = row['id'],row['view']
    time = number(row['time'])
    def tr(ko,en):
        return ko if lang=='ko' else en
    lamp = tr('켜짐','On') if q['score'] else tr('꺼짐','Off')
    if v==1:
        return tr('구슬로 켜는 조개','Light the shell'),tr(f'조개  ·  {lamp}',f'Shell  ·  {lamp}')
    if v==2:
        return tr('한 걸음은 계산 한 번','One update per step'),tr(f'같은 시간  ·  {time}걸음',f'Same time  ·  {time} step')
    if v==3:
        if i<=12:
            return tr('아래 방향을 양수로','Down is positive'),tr('처음 4  ·  목표 1  ·  차이 3','Start 4  ·  Target 1  ·  Gap 3')
        gain = number(q['gain'])
        req = number(row['gain'])
        cap = tr(f'요청 {req}배  ·  적용 {gain}배',f'Request ×{req}  ·  Apply ×{gain}')
        speed = number(q['speed'])
        direction = tr('위로','Up') if q['speed']<0 else tr('아래로','Down')
        return cap, tr(f'4 − {number(3*q["gain"])} = {speed}   ·   {direction}',
                       f'4 − {number(3*q["gain"])} = {speed}   ·   {direction}')
    if v==4:
        return tr('잘못된 가정  ·  계속 공중 속도','Wrong rule  ·  Keep air speed'),tr(
            '점선은 예상  ·  스위치는 2칸 아래','Dashed prediction  ·  Switch at 2')
    if v==5:
        return tr('첫걸음을 넷으로 나누기','Four parts of the first step'),tr(
            '공중 1/4  ·  물속 3/4','Air 1/4  ·  Water 3/4')
    if v==6:
        return tr('걸음 끝에서만 검사','Check only the endpoints'),tr(
            '깊이 2~2.1  ·  두 끝점 모두 밖','Switch at 2–2.1  ·  Both ends outside')
    if v==7:
        return tr('구슬 중심이 지난 길','Follow the center'),tr(
            f'{time}걸음  ·  점등 {q["score"]}회', f'Time {time}  ·  Lights {q["score"]}')
    if v==8:
        limit = number(q['limit'])
        left = number(q['remaining'])
        return tr(f'물속 최대 {limit}칸  ·  남은 거리 {left}칸',f'Range {limit}  ·  Remaining {left}'),tr(
            f'깊이 {number(q["centre"])}  ·  조개 {lamp}', f'Depth {number(q["centre"])}  ·  Shell {lamp}')
    if v==9:
        return tr('수면에서 검사 끝','Stop at the surface'),tr(
            '같은 입수 시각  ·  다른 허용 거리','Same entry  ·  Different ranges')
    if v==10:
        if i==40:
            return tr('처음 장면 다시 보기','Replay the opening'),tr('조개는 이미 켜졌죠','The shell is already on')
        return tr('흰 점은 판정  ·  노란 구슬은 그림','White point  ·  Gold picture'),tr(
            f'판정 {time}걸음  ·  그림 {number(q["pictureTime"])}걸음',
            f'Game {time}  ·  Picture {number(q["pictureTime"])}')
    return tr('판정과 그림을 같은 시각에','Game and picture in sync'),tr(
        f'{time}걸음  ·  물보라 {q["splashes"]}회  ·  점등 {q["score"]}회',
        f'Time {time}  ·  Splash {q["splashes"]}  ·  Lights {q["score"]}')


def label(draw,x,y,text,color=PAPER,size=36,room=840,chip=True):
    face = font(size)
    box = draw.textbbox((x,y),text,font=face,anchor='mm')
    if box[2]-box[0]>room or min(box[0],box[1])<7 or max(box[2],box[3])>977:
        raise ValueError(('Clipped shell label',text,box))
    if chip:
        draw.rounded_rectangle((box[0]-9,box[1]-6,box[2]+9,box[3]+6),9,fill=INK)
    draw.text((x,y),text,font=face,anchor='mm',fill=color)


def panel(rgb,row,pair,lang='ko'):
    if rgb.size!=(1080,1080) or len(pair)!=2:
        raise ValueError('Two stacked native panels required')
    out = Image.new('RGB',(984,984),INK)
    draw = ImageDraw.Draw(out)
    headings = titles(row,lang)
    v,i = row['view'],row['id']
    for j,log in enumerate(pair):
        if (log['panel'],log['id'],log['tick'],log['camera'])!=(j,i,row['tick'],camera(row,j)[-1]):
            raise ValueError('Mismatched shell camera')
        y0 = 60+492*j
        out.paste(rgb.crop((0,540*j,1080,540*(j+1))).resize((864,432),Image.Resampling.LANCZOS),(60,y0))
        label(draw,492,y0-32,headings[j],chip=False)
        def at(key,k=0):
            x,y = log[key][2*k:2*k+2]
            return round(60+x*.8),round(y0+y*.8)
        def tr(ko,en):
            return ko if lang=='ko' else en
        def flag(x,y,text,color,offset):
            # The line leaves the measured object untouched.
            d = 1 if offset>0 else -1
            end = x+offset
            if not y0+26<=y<=y0+406:
                raise ValueError(('Flag too close to panel edge',i,text,y))
            draw.line((x+44*d,y,end-34*d,y),fill=INK,width=10)
            draw.line((x+44*d,y,end-34*d,y),fill=color,width=5)
            label(draw,end,y,text,color,36,230)
        q = log['state']
        if not j:
            if v==3 and i>12:
                x,y = at('pictureXY')
                d = 1 if q['speed']>0 else -1
                y = max(y0+52,y)
                draw.line((x+49,y-43*d,x+49,y+21*d),fill=GOLD,width=8)
                draw.polygon([(x+33,y+17*d),(x+65,y+17*d),(x+49,y+44*d)],fill=GOLD)
            elif v==5:
                for k in range(4):
                    x = 104+k*71
                    fill = GOLD if k==0 else MINT
                    draw.rounded_rectangle((x,y0+31,x+62,y0+58),5,fill=INK,outline=fill,width=3)
                    amount = min(1,max(0,4*row['time']-k))
                    if amount:
                        draw.rectangle((x+5,y0+36,x+5+round(52*amount),y0+53),fill=fill)
            elif v in (6,7,8):
                flag(*at('switchXY'),tr('스위치','Switch'),PINK,218)
            continue
        if v==1:
            if i>=4 and at('switchXY')[1]<=y0+400:
                flag(*at('switchXY'),tr('스위치','Switch'),PINK,233)
        elif v==2:
            for key,ko,en,d in (('airXY','공중','Air',4),('trackXY','물속','Water',1)):
                label(draw,794,at(key)[1],(ko if lang=='ko' else en)+' '+number(d*row['time']),GOLD,37,185)
        elif v==3:
            for k in range(-2,5):
                x = 492+96*(k-1)
                label(draw,x,y0+292,number(k),MINT if k==1 else PAPER,35,72)
            label(draw,492,y0+65,tr('한 걸음당 칸 수','Squares per step'),MINT,36)
        elif v==4:
            flag(*at('switchXY'),tr('판 2','Plate 2'),PINK,-224)
            flag(*at('tipXY'),tr('예상 3','Tip 3'),GOLD,155)
        elif v==5:
            flag(*at('surfaceXY'),tr('수면 0','Surface 0'),MINT,-245)
            flag(*at('pictureXY'),number(q['picture']),GOLD,214)
        elif v in (6,7):
            for k,d in enumerate(('1.75','2.75')):
                flag(*at('stopsXY',k),d,PAPER,-241)
            flag(*at('switchXY'),'2',PINK,253)
        elif v==8:
            flag(*at('rangeXY'),number(q['limit']),MINT,144)
            flag(*at('switchXY'),'2',PINK,-236)
        elif v==9:
            for n,(x,branch) in enumerate(zip((225,492,759),log['comparison'],strict=True)):
                limit = number(branch['limit'])
                label(draw,x-64,y0+29,limit+tr('칸',' max'),MINT,32,116)
                if row['time']>=2.25:
                    label(draw,x+78,y0+369,tr('켬','On') if branch['score'] else tr('끔','Off'),
                          GOLD if branch['score'] else PAPER,32,75)
        elif v in (10,11) and row['reveal']:
            if v==10:
                flag(*at('pictureXY'),tr('그림','Picture'),GOLD,-224)
                flag(*at('centreXY'),tr('판정','Game'),PAPER,222)
            else:
                flag(*at('centreXY'),tr('같은 위치','In sync'),PAPER,236)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if not frames or cols<1 or any(f.size!=(984,984) for f in frames):
        raise ValueError('Expected 984 px inserts')
    result = Image.new('RGB',(375*cols,375*((len(frames)+cols-1)//cols)),INK)
    for i,f in enumerate(frames):
        result.paste(f.resize((375,375),Image.Resampling.LANCZOS),(i%cols*375,i//cols*375))
    return result
