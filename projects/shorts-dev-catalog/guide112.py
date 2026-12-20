"""Episode 112 reader's marks. Input positions come from the two actual Unity cameras."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from score112 import display, expected
from mine112 import CHUNKS

INK, IVORY = '#08182a', '#f7fbff'
GOLD, MINT, CORAL, FAINT, VIOLET = '#ffd45e', '#62f1d2', '#ff9874', '#adb9ce', '#c6adff'
FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
KEYS = ((4,30),(7,30),(12,30),(15,29),(15,30),(18,29),(22,30),(23,30),
        (24,29),(25,30),(26,30),(31,60),(33,60),(37,29),(37,30),(40,30),
        (42,60),(45,10),(45,13),(45,44),(47,16),(48,16),(50,30),(51,20),
        (51,30),(52,44),(52,46),(52,60))


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT), size)


def role(record, name):
    for key, ko, en, color in (
        ('active','활성','Here',GOLD),('ready','준비','Ready',MINT),
        ('staged','원본','Base',VIOLET),('retiring','해제 전','Leaving',CORAL),
        ('released','해제','Off',CORAL)
    ):
        if name in record[key]:
            return ko, en, color
    return '없음','Out',FAINT


def captions(row, lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    state = expected(row)
    op, view, i = row['op'], row['view'], row['id']
    here, n = state['active'], len(state['resident'])
    def tr(ko, en):
        return ko if lang=='ko' else en
    if view<=2:
        return (tr('B의 광맥  ·  흰 원은 곡괭이 끝','B ore  ·  White ring marks the pick tip'),
                tr(f'현재 {n}구역  ·  활성 B  ·  준비 ' + ' '.join(state['ready']),
                   f'{n} loaded  ·  Here B  ·  Ready ' + ' '.join(state['ready'])))
    if view in (3,4):
        return (tr('B 작업면  ·  가운데 한 칸','B wall  ·  The middle block'),
                tr('0 빈칸    1 돌    2 구리 광석    3 자갈','0 Air    1 Rock    2 Copper    3 Gravel'))
    if view in (5,6):
        end = state['cells'][5]
        h = (f"{state['height']:.2f} m" if state['moving'] else
             tr('받침','At rest') if op==1 else tr('주울 조각 1개','1 pickup') if state['pickup'] else tr('착지','Landed'))
        return (tr('광산 모형  ·  일반 바닥','Our model  ·  Solid floor') if view==5 else
                tr('광산 모형  ·  수거함','Our model  ·  Collector'),
                tr(f"출발 칸 {state['cells'][4]}    {h}    바닥 위 칸 {end}",
                   f"Start {state['cells'][4]}    {h}    End {end}"))
    if view==7:
        count = state['pairFaces']
        return (tr(f'돌 두 개  ·  면 {count}개',f'Two stones  ·  {count} faces'),
                tr('마주 보는 두 면만 펼친 모습','Two facing sides, opened out') if count==12 else
                tr('맞닿은 두 면은 제외','Touching sides left out'))
    if view==8:
        return (tr('B 작업면  ·  앞면 한 칸','B wall  ·  One square'),
                tr('바깥으로 드러난 면 1개','1 exposed face') if op==3 else
                tr('안쪽 5개  −  앞면 1개  =  4개 증가','5 inside − 1 front = 4 more'))
    if view==9:
        count = state['counts'][1]
        return tr('시점만 회전  ·  같은 구멍','Turn the view  ·  Same hole'),tr(
            f'구역별 면 수  ·  B는 {count}개',f'Faces per chunk  ·  B has {count}')
    if display(row,1)[0]=='control':
        top = tr(f'{here}에서 이동 중  ·  B 진입 전', f'In {here}  ·  Before entering B')
        return top, (tr('비교용 B 원본  ·  광석 2','B before edits  ·  Ore 2') if op==10 else
                     tr('B에 변경 적용  ·  빈칸 0','B after edits  ·  Air 0'))
    top = tr(f'광부의 위치  ·  {here} 구역',f'Miner in chunk {here}')
    if i in (43,44):
        top = tr('B 구역  ·  구멍이 난 자리','B  ·  The hole we dug')
    elif view==11:
        top = tr(f'같은 길 다시 보기  ·  {here} 구역',f'Replay  ·  Miner in {here}')
    if view==12 and op==14:
        top = tr('다시 B 구역  ·  같은 구멍','Back in B  ·  Same hole')
    event = {
        4: ('B에서 출발','Start in B'),5:('D 읽기','Read D'),6:('A 해제','Release A'),
        7: ('E 읽기','Read E'),8:('B의 변경 5칸 저장','Save 5 edits in B'),
        9: ('B 해제  ·  기록 5칸 유지','B off  ·  5 edits kept'),
        12: ('E 해제','Release E'),13:('A 읽기','Read A'),14:('D 해제','Release D')
    }[op]
    note = tr(*event)
    return top, tr(f'현재 {n}구역  ·  {note}', f'{n} loaded  ·  {note}')


def label(draw, xy, text, size, color=IVORY, max_width=860, chip=False):
    face = font(size)
    x,y = xy
    if draw.textlength(text,font=face)>max_width:
        raise ValueError(('Label exceeds phone guide',text,max_width))
    box = draw.textbbox(xy,text,font=face,anchor='mm')
    if min(box[0],box[1])<0 or max(box[2],box[3])>984:
        raise ValueError(('Clipped guide text',text,box))
    if chip:
        draw.rounded_rectangle((box[0]-10,box[1]-8,box[2]+10,box[3]+8),10,fill=INK)
    draw.text((x,y),text,font=face,anchor='mm',fill=color)


def panel(rgb, row, trace, lang='ko'):
    """Assemble a square insert. No resampling of movie time or estimated camera anchors."""
    if rgb.size!=(1080,1080) or len(trace)!=2:
        raise ValueError('Expected two stacked native views')
    titles = captions(row,lang)
    out = Image.new('RGB',(984,984),INK)
    draw = ImageDraw.Draw(out)
    for j, log in enumerate(trace):
        if (log['panel'],log['id'],log['tick'],log['kind'],log['shown'])!=(j,row['id'],row['tick'],*display(row,j)):
            raise ValueError('Wrong camera or pose')
        y0 = 60+j*492
        crop = rgb.crop((0,j*540,1080,j*540+540)).resize((864,432),Image.Resampling.LANCZOS)
        out.paste(crop,(60,y0))
        label(draw,(492,y0-32),titles[j],36)
        def pos(key, index=0):
            x,y = log[key][2*index:2*index+2]
            return round(60+x*.8), round(y0+y*.8)
        def ring(point, radius, color):
            x,y = point
            if not (60+radius<=x<=924-radius and y0+radius<=y<=y0+432-radius):
                raise ValueError(('Clipped marker',row['id'],point))
            box = (x-radius,y-radius,x+radius,y+radius)
            draw.ellipse(box,outline=INK,width=10)
            draw.ellipse((box[0]+2,box[1]+2,box[2]-2,box[3]-2),outline=color,width=5)
        kind = log['kind']
        if kind=='work':
            if row['view']<=2:
                ring(pos('tip'),15,IVORY)
            if row['id']<=44 or row['id']==52 and row['tick']>=51:
                ring(pos('aim'),24,GOLD)
        elif kind=='control':
            ring(pos('aim'),45,GOLD)
        elif kind=='map':
            for a,k in enumerate(CHUNKS):
                ko,en,color = role(log,k)
                x = pos('sections',a)[0]
                draw.rounded_rectangle((x-70,y0+10,x+70,y0+111),13,outline=color,width=4,fill=INK)
                label(draw,(x,y0+38),k,39,color)
                if row['view']==9 and k in log['resident']:
                    text = str(log['counts'][a])
                else:
                    text = ko if lang=='ko' else en
                label(draw,(x,y0+84),text,33,color,132)
            x,y = pos('helmet')
            # Point up toward the miner's feet so the arrow does not obscure
            # the ore marker just behind the helmet on the return journey.
            draw.polygon([(x-16,y+60),(x+16,y+60),(x,y+30)],fill=GOLD,outline=INK,width=3)
            if row['view']>=10 and 'B' in log['resident'] and log['cells'][6]==0:
                ring(pos('aim'),15,IVORY)
        elif kind=='detail' and row['view'] in (3,4):
            for a,value in enumerate(log['cells'][:3]):
                x,y = pos('rowXY',a)
                color = GOLD if a==1 else IVORY
                draw.rounded_rectangle((x-87,y-87,x+87,y+87),8,outline=color,width=6)
                label(draw,(x,y-2),str(value),70,color,100,chip=True)
        elif kind=='detail':
            x,y = pos('track')
            draw.line((x+50,y,x+165,y),fill=INK,width=12)
            draw.line((x+50,y,x+165,y),fill=GOLD,width=6)
            ring((x,y),35,GOLD)
    return out


def contact_sheet(images, cols=4, size=375):
    """Review at a 375 px phone width. Caller owns persistence and input checks."""
    images = list(images)
    if not images or cols<1:
        raise ValueError('Empty phone sheet')
    sheet = Image.new('RGB',(size*cols, size*((len(images)+cols-1)//cols)),INK)
    for i,image in enumerate(images):
        if image.size!=(984,984):
            raise ValueError('Unexpected guide size')
        sheet.paste(image.resize((size,size),Image.Resampling.LANCZOS),(size*(i%cols),size*(i//cols)))
    return sheet
