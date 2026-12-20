"""Cross-check Unity's independent simulation and both camera projections."""
import math
import numpy as np

from score115 import anchors,expected


def check(value,context):
    if not value:
        raise ValueError(context)


def match(row,frame,pair):
    check(len(pair)==2,(frame,'two cameras'))
    info = []
    for panel,sample in enumerate(pair):
        key = (sample['frame'],sample['panel'],sample['id'],sample['tick'],sample['view'])
        check(key==(frame,panel,row['id'],row['tick'],row['view']),('wrong camera',key))
        boards = sample['boards']
        check(len(boards)==1+int(panel==1 and row['view']==10),(key,'board count'))
        for j,b in enumerate(boards):
            state = expected(row,j==1)
            marks = anchors(row,state,panel,j==1)
            for field,value in {**state,**marks}.items():
                if field in ('x','y'):
                    same = math.isclose(value,b[field],abs_tol=.0001)
                elif field in marks:
                    same = np.shape(value)==np.shape(b[field]) and np.allclose(
                        value,b[field],rtol=0,atol=.05)
                else:
                    same = b[field]==value
                check(same,(key,j,field,b[field],value))
            x,y = b['grain']
            side = b['scale']
            diameter = side*.9*.8*375/1080
            check(side*.5<x<1080-side*.5 and side*.5<y<540-side*.5
                  and diameter>=(20 if panel==0 else 11),(key,'grain outside phone view'))
            if panel==0:
                check(x>360 and (not b['open'] or b['drawer'][0]<b['gate'][0]-side*2),
                      (key,'cutaway hidden by prop or gate'))
            else:
                check(b['origin'][0]-4.5*side>=0 and b['origin'][0]+4.5*side<=1080 and
                      b['last'][1]+1.5*side<=540,(key,'missing board edge'))
            info.append(dict(panel=panel,op=b['op'],cell=b['cell'],order=len(b['order']),
                             visits=b['visits'],processed=b['processed'],skipped=b['skipped'],
                             moves=b['moves'],dot=b['dot'],nextCount=len(b['following']),
                             grain=b['grain'],gate=b['gate'],phoneDiameter=round(diameter,2)))
    return info


def count_particle(pixels,water):
    r,g,b = pixels.astype(np.int16).transpose(2,0,1)
    return int(np.count_nonzero(((b>150)&(g>109)&(b-r>95)) if water else
                                ((r>155)&(r-g>65)&(b<90))))


def outlined(half,board):
    """Recover the selected set directly from the two mint edges of each tile."""
    cx,cy = board['origin']
    scale = board['scale']
    found = []
    for cell in range(99):
        x = round(cx+(cell%9-4)*scale)
        y = cy+(cell//9-4)*scale
        edges = []
        for sign in (-1,1):
            edge = round(y+sign*.445*scale)
            strip = half[edge-2:edge+3,x-10:x+10]
            check(strip.shape==(5,20,3),'Truncated grid')
            r,g,b = strip.transpose(2,0,1)
            edges.append(np.count_nonzero((r<150)&(g>180)&(b>150)))
        if min(edges)>=20:
            found.append(cell)
    return found


def visible(rgb,row,pair):
    """Check orientation, drawer, mark, shared mesh and particle in the captured pixels."""
    check(rgb.shape==(1080,1080,3),'Wrong frame dimensions')
    counts,highlights = [],[]
    patch = rgb[60:480,48:265]
    r,g,b = patch.astype(np.int16).transpose(2,0,1)
    prop = int(np.count_nonzero(((r>105)&(r-b>55)) | ((g>90)&(g-r>32))))
    check(prop>1200,'Missing shared hourglass')
    for j,sample in enumerate(pair):
        half = rgb[540*j:540*(j+1)]
        check(float(half[::5,::5].mean(2).std())>5,(j,'Blank panel'))
        for board in sample['boards']:
            if j==1 and row['id'] in (35,36):
                actual = outlined(half,board)
                bright = (row['id']==35)==(board['op']=='full')
                target = sorted(board['order']) if bright else []
                check(actual==target,(board['op'],'Wrong illuminated cells',actual))
                highlights.append(len(actual))
            x,y = map(round,board['grain'])
            size = board['scale']
            radius = round(.44*size)
            grain = half[y-radius:y+radius,x-radius:x+radius]
            count = count_particle(grain,board['water'])
            check(count>.19*size**2,(j,'Missing or occluded grain',count))
            if board['dot']:
                white = int(np.count_nonzero(grain.min(axis=2)>171))
                check(white>.011*size**2,(j,'Missing stamp',white))
            if not board['open'] or j==0:
                x,y = map(round,board['drawer'])
                if radius<y<540-radius:
                    gate = half[y-radius:y+radius,x-radius:x+radius]
                    red,green,blue = gate.astype(np.int16).transpose(2,0,1)
                    amber = int(np.count_nonzero((red>160)&(green>115)&(red-blue>90)))
                    check(amber>.10*size**2,(j,'Missing brass drawer',amber))
            counts.append(count)
    return dict(propPixels=prop,particlePixels=counts,highlightedCells=highlights)
