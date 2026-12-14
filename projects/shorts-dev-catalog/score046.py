"""Native reliefs. Positions are in Unity world units, with +y towards the bottom of the card."""
from weave046 import geometry, weave, highlights
from math import sin,pi,cos

G=geometry()
FOX=(
'........#....#..',
'........##..##..',
'........#r##r#..',
'.......#oofooof.',
'.......#owwwwwo#',
'........#wwwwww#',
'##......#owww##.',
'#w##..##ooow#...',
'#www##ooooww#...',
'.#wwrr##ooww#...',
'.#rrroooooww#...',
'..#rrooooow#....',
'...#rroooow#....',
'....##rr#ro#....',
'......###.##....')
assert {len(z) for z in FOX}=={16}
INK=0x181d32
LIGHT=0xffe9ad
PALETTE={'#':INK, 'f':0xffbc48, 'o':0xfa792e, 'r':0xb73627, 'w':LIGHT, '.':0x70cec4}
ANIM={2,3,4,5,6,7,8,9,11,14,15,16,18,19,20,21,22,24,25,27,28,29,30,31,32,33,34,35,36,37,39,41,43,44,45,47,48,49,50,51,53,54,55}
def view(i):
    assert i not in (1,23,38,52) and 2<=i<=55
    return next(j for j,end in enumerate((5,12,18,22,32,37,43,51,55),1) if i<=end)
def span(i):
    return 0, (32 if i in (34,36,37,50) else 20 if i in ANIM else 0)
def eye(i,t):
    if i in (24,25,26):return (0,2)[int(i==26 or (t>=.46 and (i==25 or t<.82)))]
    if i==27:return 3 if t>=.5 else 0
    if i==28:return 1 if t>=.5 else 3
    if i==29:return 2 if t>=.5 else 1
    if i in (30,31,32,54,55):return (0,1,2,2,1,0)[min(5,int(6*t))]
    return 0
def gray(v):return v*0x010101

def fox(i,t,breath=0):
    p=dict(PALETTE)
    if 39<=i<=43:
        bg=INK if i<43 or t<.45 else LIGHT
        if i==39 and t<.45:bg=PALETTE['.']
        p['.']=bg
    a=[[p[v]for v in line]for line in FOX]
    if i==5 or i in (6,7,8,9,10,53) or (i==4 and t>=.5) or (i in (11,54) and t<.5):a[6][2]=INK
    if i in (42,43) or (i==41 and t>=.45):
        for y,x in ((7,6),(7,7),(6,8),(5,8),(4,7),(3,7)):
            a[y][x]=LIGHT
    phase=eye(i,t)
    l,r=highlights(phase) if phase!=3 else (126,206)
    a[4][10:13]=[gray(l),gray(r),gray(206)]
    a[5][14]=INK
    if 33<=i<=37:
        a[9][10]=[0xfa792e,0xffb766, LIGHT][breath]
        a[10][10]=[LIGHT,0xffb766,0xfa792e][breath]
    if 44<=i<=51:
        for y in range(4):
            for x in range(4):
                q=0 if i<47 else 1 if i==47 else min(3,1+int(t*3)) if i==48 else 3
                a[y+9][x+6]=0xff942f if weave(q)[y][x]=='+' else 0xb43321
    return a

def relief(a,x,y,step,space=1):
    # dimensions, card placement, face palette. Each occupied cell has its own depth.
    return dict(w=len(a[0]),h=len(a),x=x,y=y,size=step,gap=space,colors=sum(a,[]))
def pose(i,tick):
    v=view(i);last=span(i)[1]
    assert 0<=tick<=last
    t=tick/last if last else 1
    smooth=(1-cos(pi*t))/2
    def scale(a,b):return round(a+(b-a)*smooth)
    blocks=[];angle=0;focus=0;mx=my=0
    if v in (1,7,9):
        step=48
        if i==2:angle=scale(-24,-5)
        if i==3:angle=scale(-5,0)
        if i==5:step=scale(48,30)
        if i==53:step=scale(48,32)
        if i in (54,55):step=32
        blocks.append(relief(fox(i,t),540,528,step,0 if v!=1 or i==5 else 1))
        if i in (4,5,53,54):focus=1;mx=2;my=6
        if i in (40,41,42,43):focus=1;mx=7;my=7
    elif v in (2,3,4):
        cols=10
        line='diagonal'
        if 6<=i<=10 or (i==11 and t<.5):line='doubled'
        if 15<=i<=17 or (i==14 and t>=.5) or (i==18 and t<.5):line='uneven'
        if i in (20,21,22):line='bend'
        selected=G[line]
        board=[[0x277982]*cols for _ in range(5)]
        for j,(x,y) in enumerate(selected):
            board[y][x]=LIGHT
            if i in (7,15,20) and j<min(10,int(11*t)):board[y][x]=0xffa431
        if i in (8,9,10,11):
            mx=2;my=1 if i==9 and t>=.5 else 0;focus=1
        if i in (14,16,17,18):mx=5;my=3 if line=='uneven' else 2;focus=1
        if i==6:angle=scale(-19,0)
        if i==19:angle=round(13*sin(t*pi))
        blocks.append(relief(board,540,364,84,3))
        blocks.append(relief(fox(i,t),265,817,23,0))
        if i==22:focus=2;mx=8;my=1
    elif v==5:
        a=fox(i,t)
        blocks.append(relief([row[8:15] for row in a[3:7]],540,358,109,2))
        blocks.append(relief(a,265,817,23,0))
        if i in (25,26,27,28,29):
            focus=1;mx=2 if i==27 or (i==25 and t<.46) else 3;my=1
    elif v==6:
        for lane in range(2):
            r=sin(pi*t)**2
            stop=0 if lane==0 or i<36 else round(2*r)
            bob=1 if i>=34 and lane==0 and r>.36 else 0
            a=fox(i,t,stop)
            h=309+455*lane
            blocks.append(relief(a,269,h-25*bob,25,0))
            blocks.append(relief([row[8:13]for row in a[8:12]],772,h-66*bob,66,1))
        if i>=35:focus=4;mx=2;my=1
    else:
        s=42 if i<50 else scale(42,20) if i==50 else 20
        if i==44:angle=scale(-13,0)
        for index in range(5):
            level=(0,0,0,4,4)[index]
            if i>=47 and index==1 and (i!=47 or t>=.45):level=1
            if i>=48 and index in (2,3) and (i!=48 or t>=(.29 if index==2 else .68)):level=index
            pixels=[[0xff942f if c=='+' else 0xb43321 for c in row]for row in weave(level)]
            blocks.append(relief(pixels,540+(index-2)*(4*s+10),350,s,0))
        blocks.append(relief(fox(i,t),265,817,23,0))
    return dict(view=v,id=i,tick=tick,yaw=angle,boards=blocks,focus=focus,mx=mx,my=my)
def testposes():
    for i in range(2,56):
        if i in (23,38,52):continue
        end=span(i)[1]
        for j in sorted({0,end//2,end}):
            yield pose(i,j)
