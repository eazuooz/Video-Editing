"""Episode 201. Five short labels around the warehouse and its true-scale footprints."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score201 as score

FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#081828'
WHITE='#fff9ed'
TEAL='#55f0ed'
PURPLE='#dba6ff'
WALL='#ff9274'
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
    i,v,k=row['id'],row['view'],row['clock']
    r=score.state(row)
    clock=(f'창고 실험  ·  {k}틱  ·  60틱이 1초',f'Warehouse  ·  Tick {k}  ·  60 per second')
    check=(('유닛 충돌 검사 켬','Unit collision checks on') if r['test'] else
           ('유닛 충돌 검사 끔','Unit collision checks off'))
    shared=(('두 중심이 일치해요','Both centers coincide') if r['aligned'] else
            ('밝은 부분이 겹친 자리예요','The pale area is shared') if r['overlap'] else
            ('두 원의 테두리가 맞닿아요','The two circles just touch') if r['gap']==0 else
            ('두 원이 떨어져 있어요','The circles are apart'))
    behind=(('일꾼이 반대편에 도착했어요','The worker reached the other side')
            if k==168 else shared)
    history=('스타크래프트 개발 회고','Making StarCraft')
    exit_test=(('다시 평소 이동으로','Switch back to normal movement') if k>=132 else
               ('겹침이 풀릴 때까지 채집 명령','Keep gathering until clear'))
    rows={
        1:(('좁은 길에서 마주치면?','What if two workers meet?'),
           ('직접 만든 창고  ·  초속 1.5 m','Our warehouse  ·  1.5 m per second'),
           ('아래는 위에서 본 두 일꾼의 자리','Below  ·  Each footprint from above')),
        2:(('길의 폭은 1 m','The aisle is 1 m wide'),clock,
           ('일꾼 한 명의 지름은 70 cm','Each worker is 70 cm across')),
        3:(history if i>=10 else ('길을 알아도 막혀요','They know the way but get stuck'),
           ('자체 모형  ·  두 원이 맞닿은 순간','Our model  ·  The circles touch'),
           ('70틱부터 둘 다 멈췄어요','Both stopped at tick 70')),
        4:(history,('개발자 패트릭 와이어트의 글','Developer Patrick Wyatt’s account'),
           ('창고 모형에서 조건을 바꿔 볼게요','Let’s change a rule in our warehouse')),
        5:(('같은 길  ·  다른 명령','Same path, new orders'),clock,check),
        6:(('일하는 동안 겹쳐도 돼요','Overlap allowed while working'),clock,shared),
        7:(('서로 지나친 뒤에는?','What happens after they pass?'),clock,
           ('둘 다 반대편에 도착했어요','Both reached the other end') if k==168 else shared),
        8:(('겹칠 때 정지 명령을 내리면?','What if we tell them to stop?'),clock,check),
        9:(('정지 뒤 빈자리를 찾아요','Find free space after stopping'),clock,
           ('각자 35 cm씩 물러났어요','Each moved back 35 cm') if k==98 else
           ('짧은 색 선이 각자 갈 자리예요','Short marks show where to settle')),
        10:(('문지기도 길을 막을까요?','Can a guard block the way?'),clock,
            ('문지기 앞에서 멈춰요','Stopped at the guard') if r['block']=='unit' else check),
        11:(('문지기 너머로 채집하러 가면?','Gather beyond the guard'),check,behind),
        12:(('상자를 싣고 돌아오면?','Return with a crate'),check,behind),
        13:(('일꾼 비비기  ·  명령을 바꿔요','Change orders to slip past'),clock,check),
        14:(exit_test,clock,check),
        15:(('이번에는 고정된 벽','Now try a solid wall'),clock,
            ('벽 앞에서 일꾼이 멈췄어요','The worker stopped at the wall') if r['block']=='wall'
            else ('채집 중에도 벽은 계속 검사해요','Wall checks stay on while gathering')),
        16:(('별도 실험  ·  공중 집결','Separate test  ·  Regroup in the air'),
            ('높이 2.5 m  ·  목표는 한 곳','2.5 m high  ·  One destination'),
            ('두 등이 한 점에 모였어요','Both lights reached one point') if r['aligned'] else
            ('아래 원은 공중 위치 표식이에요','Circles show where the lights are')),
        17:(('두 등이 모인 모습','Two lights in one spot'),
            ('공격은 실험에 넣지 않았어요','No attack in this test'),
            ('지상에서 일할 때와 다른 실험','Separate from the warehouse rule')),
        18:(('길은 그대로예요','The path stays the same'),check,
            ('평소 이동  ·  막힘','Normal walk  ·  Blocked') if i==54 else
            ('채집과 반납  ·  통과','Gather and return  ·  Pass through'))
    }
    return tuple(a[lang=='en'] for a in rows[v])


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def local(row,lang):
    r=score.state(row)
    names={
        'move':('일반 이동','Move'), 'stand':('도착','Arrived'),
        'stop':(('자리 조정','Move apart') if r['recovering'] else ('정지','Stopped')),
        'gather':('채집 중','Gather'), 'return':('반납 중','Return'),
        'rally':('공중 조명','Air light')
    }
    for j,u in enumerate(r['units']):
        if u['kind']=='guard':
            name=('문지기  ·  유닛','Guard  ·  Unit')
        elif u['kind']=='lamp':
            name=('공중 조명 '+str(j+1),'Air light '+str(j+1))
        else:
            prefix=('빈손','Empty') if not u['cargo'] else ('상자','Crate')
            name=tuple(a+'  ·  '+b for a,b in zip(prefix,names[u['job']]))
        color={score.CYAN:TEAL,score.GOLD:GOLD,score.GUARD:PURPLE}[u['rgb']]
        yield name[lang=='en'],281+517*j,color
    if r['wall']:
        yield ('고정 벽  ·  30 cm','Wall  ·  30 cm')[lang=='en'],798,WALL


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
        dx,dy,face=_fit(text,maxsize,980,60)
        result.append((text,540-dx,y-dy,face,color))
    for text,x,color in local(row,lang):
        dx,dy,face=_fit(text,43,483,55)
        result.append((text,x-dx,640-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Expected the square warehouse view')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    draw.rectangle((28,606,1051,673),fill=INK)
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
