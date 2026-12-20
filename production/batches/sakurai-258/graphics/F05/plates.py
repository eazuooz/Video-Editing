"""GR05. The two original illustrations and the layer mask are drawn from scratch."""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from early import Frame, Y, R, G, M, WHITE, GRID, clamp

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (21, 25, 23, 25, 22, 24, 23, 24, 22, 25, 27, 10)))
CUE_FRAMES = {}
WHOLE = (0, 0, 1920, 1080)


def cue(scene, number, default):
    times = CUE_FRAMES.get(scene, ())
    return times[number-1] if len(times) >= number else round(60*REFERENCE_SECONDS[scene]*default)


def audio_windows(scene):
    if scene == '03':
        return (('hot', 0., 8/REFERENCE_SECONDS[scene], 1.5, 9.5),)
    return ()


def facets(d, points, crest, face, edge):
    d.polygon(points, face)
    d.line(crest, fill=edge, width=7, joint='curve')


@lru_cache(3)
def lava(mode):
    """A stepped causeway. Only the light from the pool and its reflected edge change."""
    im = Image.new('RGB',(960,540),'#361725')
    d = ImageDraw.Draw(im)
    pool, seam, rim = (
        ('#cc382a','#ee6540','#693032'),
        ('#ff9f20','#fff5ac','#693032'),
        ('#bb2823','#eb5634','#ff8737'))[mode]
    for j,c in enumerate(('#56212c','#80242a','#a02c28')):
        d.ellipse((-140+j*170,72+j*52,1100-j*180,500),fill=c)
    d.polygon([(0,205),(102,163),(180,198),(274,123),(317,135),
               (419,163),(547,152),(681,171),(782,86),(960,115),
               (960,287),(0,287)],'#471727')
    d.polygon([(0,226),(360,196),(960,225),(960,540),(0,540)],pool)
    for i in range(48):
        x, y = (i*173)%966, 230+(i*47)%320
        d.line([(x,y),(x+32,y+3),(x+67,y),(x+82,y-6)], fill=seam, width=2+i%6)
    for j in range(5):
        x,y=118+j*178,150-(j%2)*52
        if j in (1,2,3):
            continue
        d.polygon([(x-100,240),(x-76,y),(x-15,y-100),(x+15,y-79),(x+37,y+7),(x+74,211)],
                  '#251222')
        d.polygon([(x-15,y-100),(x-7,y),(x+74,211),(x+41,y),(x+15,y-79)],'#5e2430')
    # Center, top, half width and height of successive stones.
    for x,y,w,h in ((463,164,78,23),(406,194,104,26),(444,226,131,36),
                    (554,271,155,49),(626,332,180,62),(496,410,227,85),(307,519,310,134)):
        lip=[(x-w,y+h*0.6),(x-w*0.43,y+h),(x+w*0.76,y+h*0.9),(x+w,y+h*0.32)]
        d.polygon(lip+[(x+w-14,y+h*1.54),(x+w*0.7,y+h*1.71),
                       (x-w*0.42,y+h*1.9),(x-w+9,y+h*1.4)],rim)
        d.polygon([(x-w,y+h*0.6),(x-w*0.43,y+h),(x-w*0.43,y+h*1.9),
                   (x-w+9,y+h*1.4)],'#b9422c' if mode==2 else '#421d2b')
        d.polygon(lip+[(x+w*.6,y),(x-w*.6,y)],'#251d31')
        d.line(lip, fill='#ffcc77' if mode==2 else '#703039', width=4)
        d.line([(x-w*.58,y+h*.15),(x-w*.33,y+h*.4),(x-w*.41,y+h*.53)],fill='#51303e',width=4)
    for j in range(31):
        x,y=56+(211*j)%866, 5+(33*j)%243
        d.ellipse((x-2,y-3,x+2,y+3),fill='#ffa347')
    return im


@lru_cache(6)
def cavern(layer,other=False):
    # All three palettes use identical silhouettes. The lamp is at (610,210)
    # and the pool begins at y=388.
    dark, rock, side, base, pool, edge, brass, glow, core = {
        'first':('#563e38','#7f604d','#634c43','#886c54','#765d4b','#96704e','#ae7746','#ae7c4a','#ddad6d'),
        'warm':('#22131b','#885333','#43242b','#b97940','#764333','#d49146','#f5aa42','#ffad37','#fff7be'),
        'cool':('#120f23','#573680','#321f52','#8b69b0','#33215b','#815ba6','#ae96d9','#bb8bff','#f1deff'),
    }[layer]
    im=Image.new('RGB',(960,540),dark)
    d=ImageDraw.Draw(im)
    d.polygon([(50,449),(118,160),(322,35),(538,85),(740,34),(941,200),(910,449)],rock)
    d.polygon([(134,410),(259,202),(334,207),(417,106),(533,150),
               (655,83),(810,217),(852,414)],side)
    for j in range(7):
        x=220+j*89
        y=100+(j*43)%76
        d.polygon([(x,y+29),(x+19,y+65),(x+26,y+8)],rock)
    # Far shore, two receding ridges and a faceted waterline.
    d.polygon([(139,405),(232,325),(297,332),(391,285),(488,299),
               (631,338),(772,287),(930,354),(930,430)],rock)
    d.polygon([(117,399),(295,342),(462,318),(566,369),(739,332),
               (960,338),(960,414)],side)
    d.rectangle((0,388,960,540),pool)
    for j in range(61):
        x,y=(j*193)%960,391+(j*47)%150
        d.line((x,y,x+14+j%63,y),fill=edge if j%3 else side,width=1+j%3)
    for x,w,h in ((312,138,43),(440,60,26),(834,133,76),(112,136,82)):
        crest=[(x-w,417),(x-w*.5,402-h),(x+w*.3,394-h),(x+w,409)]
        facets(d,crest+[(x+13,426)],crest,dark,rock)
        d.line((x-w,431,x+w,421),fill=base,width=4)
    for j in range(9):
        x,y=143+j*88, 22+(j*29)%71
        d.polygon([(x-70,0),(x+25,y),(x+77,0)],dark)
        d.polygon([(x,0),(x+25,y),(x+44,0)],side)
    for x,sgn in ((0,1),(960,-1)):
        shift=45 if other else 0
        outline=[(x,0),(x+sgn*(253+shift),0),(x+sgn*(213+shift),74),
                 (x+sgn*117,179),(x+sgn*(175-shift),262),(x+sgn*157,359),
                 (x+sgn*216,465),(x+sgn*350,540),(x,540)]
        d.polygon(outline,dark)
        d.polygon([outline[k] for k in (3,4,5)]+[(x+sgn*61,425)],side)
        d.polygon([outline[k] for k in (5,6,7)]+[(x+sgn*74,509)],side)
        d.line((x+sgn*151,360,x+sgn*232,477),fill=rock,width=6)
    # Warm light on the water, distinct from the cool ripples.
    for j in range(16):
        y=391+8*j
        width=24+2*j+(25*j)%52
        cx=610+(j*19)%39-20
        if other:
            cx+=j*3
        tint=('#785194' if j%4 else '#b79acc') if layer=='cool' else (glow if j%4 else core)
        d.line((cx-width,y,cx+width,y),fill=tint,width=4+j%3)
    # Brass rail, suspension and lamp.
    d.line((610,1,610,145),fill=dark,width=12)
    d.line((609,0,609,145),fill=brass,width=3)
    d.ellipse((591,115,629,156),outline=brass,width=7)
    d.polygon([(521,173),(610,135),(699,173),(683,187),(535,187)],dark)
    d.line([(521,173),(610,135),(699,173)],fill=brass,width=6)
    d.polygon([(537,182),(683,182),(666,281),(554,281)],glow)
    d.polygon([(568,184),(651,184),(644,265),(576,265)],core)
    for x in (538,567,652,682):
        d.line((x,180,610+(x-610)*.8,276),fill=dark,width=8)
    d.rectangle((543,270,676,283),dark)
    d.line((543,282,676,282),fill=brass,width=6)
    d.polygon([(554,288),(666,288),(610,310)],dark)
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if other else im


@lru_cache(4)
def layer_mask(position):
    """Black reveals the warm bottom layer. A gray reflection blends both layers."""
    mask=Image.new('L',(960,540),255)
    d=ImageDraw.Draw(mask)
    for start,x,y,dx,dy,rad,fade in ((0,610,130,0,161,102,0),(12,553,453,117,0,65,155 if position==25 else 0)):
        u=clamp((position-start)/12)
        if u:
            a,b=x+int(dx*u),y+int(dy*u)
            for px,py in ((x,y),(a,b)):
                d.ellipse((px-rad,py-rad,px+rad,py+rad),fill=fade)
            d.line((x,y,a,b),fill=fade,width=2*rad)
    return mask.filter(ImageFilter.GaussianBlur(24))


@lru_cache(6)
def gallery(stage,other=False):
    if stage in ('first','warm','cool'):
        return cavern(stage,other)
    mask=layer_mask(25 if stage=='final' else 24)
    if other:
        mask=mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return Image.composite(cavern('cool',other),cavern('warm',other),mask)


def place(f,art,x,y,w):
    f.im.paste(art.resize((w,w*9//16),Image.Resampling.BILINEAR),(x,y))


def pair(f,before,after,left,right):
    for x,art,label,color in [(88,before,left,M),(1000,after,right,Y)]:
        place(f,art,x,195,832)
        f.text(x+416,722,label,42,color)


def volcanic(i,intro):
    scene='01' if intro else '04'
    title='“돌길을 조금 더 뜨거워 보이게 해 주세요”' if intro else '길이 얼마나 뜨거운지 보여 주는 두 방법'
    f=Frame(title,'가상 시안  ·  화산')
    if intro and i<cue(scene,3,.27):
        place(f,lava(0),416,166,1088)
        f.note('어디부터 바꾸시겠어요?')
    else:
        ready=not intro or i>=cue(scene,4,.4)
        pair(f,lava(1),lava(2 if ready else 0),'용암 전체를 밝게','길의 옆면에만 빛을' if ready else '처음 시안')
        if intro and i>=cue(scene,6,.62):
            f.note('같은 요청에서 갈라진 두 장의 그림')
        if not intro and i>=cue(scene,5,.44):
            f.arrow(1705,659,1545,632,Y,8)
            if i>=cue(scene,8,.76):
                f.note('옆은 달구고, 윗면은 어둡게 남겨 주세요.')
    return f.im


def first_look(i):
    f=Frame('동굴에서 어디가 먼저 보이나요?','가상 시안  ·  광산')
    if i<cue('02',6,.54):
        place(f,gallery('first'),416,166,1088)
        if i>=cue('02',2,.1):
            f.dot(1107,410,Y,108,True)
        if i>=cue('02',5,.42):
            f.arrow(1107,553,1107,614,Y,8)
    else:
        pair(f,gallery('first'),gallery('final'),'처음 받은 그림','등불을 남긴 제안')
        if i>=cue('02',7,.66):
            f.note('리터칭   ·   그림에서 바꾸고 싶은 곳을 직접 손보기')
    return f.im


def boss(i,grab):
    frozen=i>=480
    f=Frame('용암 곁에서도 탄이 보이는 이유','메트로이드 드레드  ·  LongplayArchive  ·  '+('정지' if frozen else '1배속'))
    f.pic(336,161,1248,702,grab('hot',4 if frozen else 1.5+i/60),WHOLE)
    if frozen:
        f.dot(1115,462,Y,76,True)
        if i>=cue('03',6,.65):
            f.line(1107,814,1479,814,R,10)
        if i>=cue('03',7,.77):
            f.arrow(884,338,884,442,G,10)
    return f.im


def single(i):
    f=Frame('방이 백 개라면 몇 장을 손볼까요?','작업 예시')
    chosen=i>=cue('05',4,.4)
    for j in range(100):
        a,b=j%10,j//10
        x,y=108+61*a,197+55*b
        c=Y if chosen and j==45 else GRID
        f.d.rectangle((x,y,x+49,y+39),fill=c)
    if chosen:
        f.arrow(736,469,858,469,Y)
        place(f,gallery('first'),898,191,832)
        if i>=cue('05',5,.50):
            f.text(1314,722,'한 장에 5~10분만 써 보기',46,Y)
        if i>=cue('05',6,.62):
            f.note('무엇을 바꾸고, 무엇을 지킬까?')
    else:
        f.text(1295,465,'모든 방을 하나씩?',56,M)
    return f.im


def stack(i):
    f=Frame('원본은 그대로 두고, 위층만 바꾸기','레이어 원리')
    duplicate=i>=cue('06',3,.28)
    adjusted=i>=cue('06',5,.50)
    top=gallery('warm' if adjusted else 'first')
    place(f,top,86,180,1056)
    place(f,gallery('first'),1270,515,384)
    f.text(1744,624,'원본',39,M)
    if duplicate:
        place(f,top,1270,194,384)
        f.text(1744,302,'복사본',39,Y)
        f.arrow(1462,497,1462,426,G)
    if adjusted:
        f.text(620,823,'명암 대비   ·   밝고 어두운 차이를 키우기',41,Y)
    else:
        f.note('레이어   ·   그림을 담는 한 겹')
    return f.im


def hue(i):
    f=Frame('벽을 보라색으로 바꾸면','색상 비교')
    pair(f,gallery('warm'),gallery('cool'),'명암을 키운 동굴','보라색으로 바꾼 위층')
    if i>=cue('07',5,.48):
        f.dot(1529,380,Y,90,True)
    if i>=cue('07',6,.62):
        f.arrow(1530,482,1530,535,Y,8)
    if i>=cue('07',7,.75):
        f.note('등불과 그 아래만 다시 열어 볼까요?')
    return f.im


def stroke(i):
    f=Frame('마스크로 필요한 곳만 열기','마우스  ·  원리 도식')
    def step(n,default):
        return round(12*clamp((i-cue('08',n,default)+2)/65))
    pos=step(5,.49)+step(7,.76)
    mask=layer_mask(pos)
    art=Image.composite(gallery('cool'),gallery('warm'),mask)
    place(f,art,86,176,1072)
    place(f,mask.convert('RGB'),1210,237,624)
    f.text(1522,671,'위층의 레이어 마스크',41,WHITE)
    f.text(1522,735,'흰색은 보이고, 검정은 가려요',36,M)
    if pos:
        if pos<=12:
            a,b=610,130+pos*161/12
        else:
            a,b=553+(pos-12)*117/12,453
        x,y=1210+int(a*.65),237+int(b*.65)
        f.d.polygon([(x,y),(x+11,y+52),(x+22,y+37),(x+36,y+59),(x+46,y+54),(x+34,y+32),(x+52,y+31)],
                    fill=Y,outline='#271c16',width=3)
    f.text(620,826,'수면까지 이어진 노란빛' if pos>12 else '등불에 돌아온 노란빛' if pos else '두 장을 포갠 결과',42,Y)
    return f.im


def scale(i):
    f=Frame('멀리서 볼 때, 시선이 가는 순서는?','세 장 비교')
    done=i>=cue('09',6,.64)
    for j,(name,label) in enumerate([('first','갈색 초안'),('cool','보라색 위층'),('final' if done else 'lit','반사광 조절' if done else '등불과 반사광')]):
        x=86+j*597
        place(f,gallery(name),x,262,552)
        f.text(x+276,649,label,43,Y if j==2 else M)
    if i>=cue('09',4,.38):
        f.arrow(1784,488,1712,516,Y,8)
    if done:
        f.note('등불이 먼저, 그다음 물 위의 빛')
    return f.im


def glint(i,grab):
    if i<705:
        f=Frame('움직이는 물에선 빛이 어떻게 보일까요?','언리얼 엔진  ·  1배속')
        f.pic(336,161,1248,702,grab('water',i/60),WHOLE)
    else:
        f=Frame('계속 바뀌는 반사광의 모양','언리얼 엔진  ·  정지 비교')
        pair(f,grab('water',0),grab('water',10.8),'시작할 때','10.8초 뒤')
        f.dot(522,390,Y,72,True)
        f.dot(1485,382,Y,78,True)
        if i>=cue('10',8,.81):
            f.note('빛의 세기는 참고하고, 모양은 물결에 맡겨요.')
    return f.im


def brief(i):
    f=Frame('다음 방에도 적용할 짧은 메모','가상 감수 예시')
    place(f,gallery('final'),88,191,816)
    f.text(496,697,'먼저 손본 방',40,M)
    if i>=cue('11',5,.44):
        place(f,gallery('final',True),1008,191,816)
        f.text(1416,697,'다음 방에서 살린 등불',40,Y)
        if i>=cue('11',7,.67):
            f.note('시선의 순서는 같게, 잔물결은 다르게')
    else:
        for j,txt in enumerate(['등불이 먼저 보이게','반사광은 등보다 약하게','잔물결은 장면에 맞게']):
            if i>=cue('11',j+2,.12+.1*j):
                f.text(1071,288+135*j,txt,48,Y if j==0 else WHITE,'l')
    return f.im


def recap(i):
    f=Frame('한 장으로 방향을 맞추는 법','정리')
    place(f,gallery('final'),86,191,976)
    for j,txt in enumerate(['한 장만 직접 고쳐 보기','먼저 보일 것 정하기','표현은 그릴 사람에게']):
        if j==0 or i>=cue('12',j+1,j/3):
            f.text(1184,301+134*j,txt,47,(G,Y,WHITE)[j],'l')
    return f.im


def render(scene,progress,grab):
    i=round(progress*60*REFERENCE_SECONDS[scene])
    if scene in ('01','04'):
        return volcanic(i,scene=='01')
    if scene=='03':
        return boss(i,grab)
    if scene=='10':
        return glint(i,grab)
    return {'02':first_look,'05':single,'06':stack,'07':hue,'08':stroke,
            '09':scale,'11':brief,'12':recap}[scene](i)
