"""Validate both GL cameras, terrain counts and the actual read/save/release journal."""
from math import sin, cos, hypot, radians, isclose

from score112 import expected, display


def events(prev, row):
    mode, end = row['mode'], row['op']
    initial = prev is None or prev['mode']!=mode or end<prev['op']
    start = 0 if initial else prev['op']
    actions = []
    if initial and mode!=3:
        actions.extend(['read A A','read B AB','read C ABC'])
        if mode==0:
            actions.extend(['read D ABCD','read E ABCDE'])
    order = ('read D ABCD','release A BCD','read E BCDE','save B BCDE','release B CDE',
             'read B BCDE','restore B BCDE','release E BCD','read A ABCD','release D ABC')
    actions.extend(order[max(0,start-4):max(0,end-4)])
    return '|'.join(actions)


def anchors(row, panel):
    """Independent orthographic projection in upper-left panel pixels."""
    kind, _ = display(row,panel)
    x,v,i = row['x'],row['view'],row['id']
    raised = v in (5,6)
    target = (17.5,4.5,2) if raised else (14.5,3.5,5) if v in (3,4) else (20.5,3.5,5)
    tx,ty,tz = target
    cx,cy,cz = tx-.48,ty-.36,tz
    dx,dy,dz = 0,-.17,1
    width = 10
    if kind=='map':
        cx,cy,cz,width,dy = 30,3.6,4,65,-.84
    elif kind=='pair':
        cx,cy,cz = 0,0,0
        width,dx,dy = (3.6,0,0) if panel else (5.2,.39,-.42)
    elif kind=='net':
        cx,cy,cz,width,dx = 20.5,3.5,6,7.75,-.22
    elif kind=='control':
        cx,cy,cz,width,dx,dy = 20.5,3.5,5,6,.18,-.13
    elif raised:
        cx,cy,cz,width,dx,dy = 17.5 if panel else 17,3.5,2.5,13.6,-.52 if panel else .11,-.1
    elif kind=='detail':
        cx,cy,cz,width,dy = tx,ty,tz,4.7,0
    elif v>=10:
        cx,cy,cz,width = x,3.5,4.3,12
    elif v==9:
        dx,dz,cx = sin(radians(row['yaw'])),cos(radians(row['yaw'])),tx-.38
    def pixel(a,b,c):
        u,h,w = a-cx,b-cy,c-cz
        d = hypot(dx,dz)
        across = (u*dz-w*dx)/d
        up = (h*d-dy*(u*dx+w*dz)/d)/hypot(d,dy)
        return [540+1080*across/width,270-1080*up/width]
    state = expected(row)
    height = state['height'] if state['moving'] else 5.5 if row['op']==1 else 1.5
    points = dict(aim=pixel(*target),rowXY=sum((pixel(a+.5,3.5,5) for a in (13,14,15)),[]),
                  track=pixel(17.5,height,2.5),sections=sum((pixel(6+a*12,7.2,5) for a in range(5)),[]),
                  helmet=[],tip=[])
    if kind in ('map','work'):
        walking = i>=45
        face = -1 if i>=49 and (i<52 or row['tick']<58) else 1
        gait = sin((x-19.35)*4) if walking else 0
        shoulder = (2 if raised else 1)+1.65+.065*gait*gait
        head = x+.09*row['swing']
        depth = 1.29 if raised else 4.18
        points['helmet'] = pixel(head,shoulder+.73,depth)
        a,b,c = head+.49*face,shoulder+.08,depth
        if walking:
            tip = a+.41*face,b+1.12+.06*gait,c+.32
        else:
            u,h,w = tx-a,ty-b,tz-c
            d = hypot(u,w)
            angle = radians(61*(1-row['swing']))
            mag = cos(angle)-sin(angle)*h/d
            tip = a+mag*u,b+cos(angle)*h+sin(angle)*d,c+mag*w
        points['tip'] = pixel(*tip)
    return points


def match(row, frame, pair, prev=None):
    if len(pair)!=2:
        raise ValueError('Missing camera')
    state = expected(row)
    for j, log in enumerate(pair):
        kind,shown = display(row,j)
        checks = dict(state,frame=frame,panel=j,id=row['id'],tick=row['tick'],op=row['op'],view=row['view'],
                      events=events(prev,row),kind=kind,shown=shown,x=row['x'],
                      netFaces=(1 if row['op']==3 else 5) if kind=='net' else 0)
        for k,want in checks.items():
            actual = log[k]
            ok = isclose(actual,want,rel_tol=0,abs_tol=1e-5) if k in ('x','height') else actual==want
            if not ok:
                raise ValueError((frame,j,k,want,actual))
        for k,want in anchors(row,j).items():
            actual = log[k]
            if len(actual)!=len(want) or not all(isclose(a,b,rel_tol=0,abs_tol=.035) for a,b in zip(actual,want)):
                raise ValueError((frame,j,k,want,actual))
        if row['swing']==1 and kind=='work' and not 0<=log['tipError']<.0001:
            raise ValueError((frame,'Pickaxe missed'))
    return dict(frame=frame,id=row['id'],tick=row['tick'],view=row['view'],op=row['op'],x=row['x'],
                events=pair[0]['events'],shown=[a['shown'] for a in pair],
                loadedCount=len(state['resident']),visibleCounts=[len(a['shown']) for a in pair],**state)
