"""Guide the eye from the actual bellows to measured points in the dual camera experiment."""
from PIL import ImageDraw
from layout100 import font
from flight111 import require, AUDIT, score
from clock111 import word_edges
from series import read,sha

INK='#091620'
GOLD='#ffdc63'
OK='#8cffe1'
PROBLEM='#ff9681'
WORDS={
    1:[('손','hand')],5:[('두','grip')],6:[('줄이면','gap')],7:[('오른쪽','gap')],
    8:[('반대편','fixed')],9:[('파란','ring')],10:[('손','ring')],11:[('손목은','ring')],
    12:[('파란','ring')],13:[('바꾸면','ring')],14:[('어깨부터','distance')],
    16:[('어깨와','shoulder'),('팔꿈치,','elbow'),('손목을','wrist')],
    23:[('옆으로','elbow')],27:[('팔꿈치만','elbow')],29:[('바꿔볼게요.','align')],
    30:[('파란','ring')],33:[('주름이','bellows')],36:[('57cm예요.','length')],37:[('흰','wrist'),('파란','ring')],
    38:[('5cm','gapSize')],40:[('손잡이만','grip')],41:[('흰','wrist')],42:[('손도','hand')],44:[('닿는','ring')]
}
# Measured in the square game insert. Only the visual guide moves between samples.
TRACKS={
    'G1':[(39,712,763),(40,714,760),(44,731,715),(48,751,650),
          (52,728,633),(56,687,623),(60,689,638),(64,697,667)],
    'G2':[(91,497,637),(96,524,645),(100,592,710),(104,566,726),
          (108,558,687),(112,472,677),(116,375,700),(120,367,643),(124,487,624),(127,545,626)],
    'G3':[(57,915,681),(60,917,678),(64,875,690),(68,808,738),(72,804,742),
          (76,713,661),(80,625,633),(84,607,671),(88,661,740),(92,636,703),(96,604,711)]}


def timing(cues,blind):
    audit=read(blind/'audit.json')
    require(sha(blind/'audit.json')==AUDIT,'Recheck concertina audio')
    moves={}
    for i,schedule in WORDS.items():
        c=cues[i-1]
        k=f'asr/c{i:03}.json'
        require(sha(blind/k)==audit['files'][k] and c['id']==i,'Mismatched speech')
        edges,words=word_edges(read(blind/k),c['samples'],c['lead'])
        require(edges==c['edges'],'Edited onset')
        out=[]
        for word,kind in schedule:
            found=[a for j,t,a,b in words if t==word]
            require(len(found)==1 and (not out or found[0]>out[-1][0]),(i,word,words))
            out.append([found[0],kind])
        moves[str(i)]=out
    return moves


def current(marks,i,j):
    return next(((kind,j-edge) for edge,kind in reversed(marks.get(str(i),[])) if j>=edge),(None,0))


def arrow(d,x,y,age,direction=1,colour=GOLD):
    x=round(x)
    y=round(y-direction*14*max(0,1-age/8)**2)
    vertices=[(x+u,y-direction*v) for u,v in ((0,0),(-34,37),(-13,37),(-13,80),
                                                  (13,80),(13,37),(34,37))]
    require(all(4<=a<980 and 4<=b<980 for a,b in vertices),('Pointer outside inset',x,y))
    d.polygon(vertices,fill=colour,outline=INK,width=5)


def badge(d,txt,colour=OK,center=(156,54),size=38):
    face=font(size,False)
    x,y=center
    w=round(d.textlength(txt,font=face)/2+19)
    require(7<=x-w<x+w<=977 and 40<=y<=944,(txt,x,w))
    d.rounded_rectangle((x-w,y-34,x+w,y+34),16,fill=INK,outline=colour,width=3)
    d.text((x,y-2),txt,font=face,anchor='mm',fill=colour)


def track(key,i):
    points=TRACKS[key]
    for (a,x,y),(b,u,v) in zip(points,points[1:]):
        if a<=i<=b:
            return x+(u-x)*(i-a)/(b-a),y+(v-y)*(i-a)/(b-a)
    raise ValueError('Guide outside its observed game excerpt')


def game(pic,row,mark):
    kind,age=mark
    key=row['shot']
    d=ImageDraw.Draw(pic)
    if key=='G2':
        d.text((492,79),'연주할 때 주름의 폭',font=font(54,False),fill=OK,anchor='mm')
    if kind:
        require(kind==('bellows' if key=='G2' else 'hand'),'Marker on the wrong player')
        x,y=track(key,row['sourceIndex'])
        arrow(d,x,y-(124 if key=='G2' else 97),age)
    return pic


def engine(pic,pose,rec,mark):
    i=pose['id']
    kind,age=mark
    m=rec['detail']
    d=ImageDraw.Draw(pic)
    if i in (5,6,7,29,30,31):
        value=m['wristGap']
        badge(d,f"오차 {value:.0f} cm" if value<.01 or value>=1 else '손목 일치',PROBLEM if value>1 else OK)
    elif i in (13,14,15):
        badge(d,f"{m['distance']:.1f} cm",GOLD)
    elif 19<=i<=27:
        badge(d,f"{m['angle']:.1f}°",GOLD)
    elif i==36 and kind=='length':
        badge(d,f"{sum(m['lengths'][:2]):.0f} cm")
    elif i in (39,40,41) or i==38 and kind=='gapSize':
        gap=m['wristGap']
        badge(d,f"차이 {gap:.1f} cm" if gap>=.05 else '손목 일치',PROBLEM if gap>=.05 else OK)
    if kind in (None,'gapSize','length'):
        return pic
    points=score.ref.geometry(pose,1)
    def xy(name):
        return tuple(v*984/1080 for v in points[name])
    if kind=='gap':
        x,y=xy('leftPalm')
        arrow(d,x,y-74,age,colour=PROBLEM)
    elif kind in ('grip','fixed','align'):
        x,y=xy('rightPalm' if kind=='fixed' else 'leftPalm')
        arrow(d,x,y-72,age)
    elif kind in ('wrist','ring','distance'):
        x,y=xy('leftWrist' if kind=='wrist' else 'target')
        arrow(d,x,y-38,age,colour='#ffffff' if kind=='wrist' else GOLD)
    elif kind in ('shoulder','elbow'):
        x,y=xy('leftShoulder' if kind=='shoulder' else 'leftElbow')
        # Mark the endpoint without touching the gold sector on the inside of the joint.
        d.ellipse((x-30,y-30,x+30,y+30),outline=INK,width=10)
        d.ellipse((x-28,y-28,x+28,y+28),outline=GOLD,width=6)
    else:
        raise ValueError(kind)
    return pic
