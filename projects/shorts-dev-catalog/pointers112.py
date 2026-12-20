"""Marks follow whole words on the edit clock and positions from the native camera."""
import math
from PIL import ImageDraw
import guide112 as base
from flight112 import require,ROOT,AUDIT
from clock112 import word_edges
from series import sha,read

# The second value is the display state, not a guessed subtitle duration.
WORDS={
    4:[('다섯','ABCDE')],5:[('한','B')],6:[('다섯','ABCDE')],
    7:[('같은','ore')],8:[('선구역과','B'),('왼쪽,','BA'),('오른쪽만','BAC')],
    9:[('3곳만','ABC')],10:[('광석은','ore')],
    11:[('돌마다','names')],12:[('아래','names'),('번호를','numbers')],
    13:[('돌은','middle')],14:[('모두','numbers')],
    16:[('0으로','middle')],17:[('가운데만','middle')],
    35:[('벽으로','ore')],36:[('앞면만','ore')],
    43:[('구멍을','ore')],44:[('광석이','ore')],
    50:[('광석이','original')],55:[('셋만','ABC')]
}


def timing(cues,blind):
    audit=read(blind/'audit.json')
    require(sha(blind/'audit.json')==AUDIT,'Changed recognition')
    marks={}
    for i,schedule in WORDS.items():
        c=cues[i-1]
        name=f'asr/c{i:03}.json'
        file=blind/name
        require(c['id']==i and sha(file)==audit['files'][name],'Cue changed')
        edges,words=word_edges(read(file),c['samples'],c['lead'])
        require(edges==c['edges'],'Word edges changed')
        moves=[]
        for word,kind in schedule:
            edge,=[a for j,t,a,b in words if t==word]
            require(not moves or edge>moves[-1][0],'Event order')
            moves.append([edge,kind])
        if i==12 and moves[0][0]>0:
            moves.insert(0,[0,'names'])
        marks[str(i)]=moves
    return marks


def arrow(draw,x,y,age,direction=1):
    # Tip points down for an object, up for an underline below the map.
    shift=round(18*(1-min(1,age/10))**2)
    tip=y-shift*direction
    coordinates=[(x+a,tip-b*direction) for a,b in ((0,0),(-30,34),(-12,34),(-12,76),(12,76),(12,34),(30,34))]
    require(all(6<=u<=978 and 6<=v<=978 for u,v in coordinates),'Pointer outside the inset')
    draw.polygon(coordinates,fill=base.GOLD,outline=base.INK,width=5)


def current(moves,j):
    return next(((kind,j-a) for a,kind in reversed(moves) if j>=a),(None,0))


def engine(panel,c,j,pair,marks):
    kind,age=current(marks.get(str(c['id']),()),j)
    if not kind:
        return panel
    draw=ImageDraw.Draw(panel)
    top,bottom=pair
    if kind in ('ore','original'):
        slot=int(kind=='original')
        x,y=pair[slot]['aim']
        x,y=round(60+.8*x),round(60+492*slot+.8*y)
        arrow(draw,x,y-(54 if slot else 32),age)
    elif kind in ('names','middle','numbers'):
        require(bottom['kind']=='detail','Show the three cell labels')
        for cell in range(3):
            u,v=bottom['rowXY'][cell*2:cell*2+2]
            x,y=round(60+.8*u),round(552+.8*v)
            if kind=='names':
                require(bottom['cells'][cell]==1,'No rock here')
                draw.rounded_rectangle((x-61,y-60,x+61,y+60),radius=12,fill=base.INK)
                base.label(draw,(x,y-2),'돌',64,base.GOLD if cell==1 else base.IVORY,112)
            elif kind=='numbers' or cell==1:
                arrow(draw,x,y+91,age,-1)
    else:
        require(bottom['kind']=='map' and set(kind)<=set(bottom['resident']),'Inactive area')
        for k in kind:
            x=round(60+.8*bottom['sections']['ABCDE'.index(k)*2])
            arrow(draw,x,857,age if k==kind[-1] or kind in ('ABC','ABCDE') else 10,-1)
    return panel


def game(pic,row):
    k=row['window']
    i=row['sourceIndex']
    draw=ImageDraw.Draw(pic)
    if k=='G1' and 96<=i<=117:
        # The right-hand peak stays near x=0.74 until the camera swings left.
        arrow(draw,731,182,(i-96)*2+row['phase'])
    if k=='G2a' and 69<=i<=94:
        # The selection tilts. Point at the group of red flecks within the line.
        arrow(draw,335,312,(i-69)*2+row['phase'])
    if k=='G2a' and 128<=i<=139:
        arrow(draw,302,346,(i-128)*2+row['phase'])
    return pic
