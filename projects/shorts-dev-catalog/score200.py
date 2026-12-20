"""Scripted phases of the paper-table experiment. All mesh coordinates use half cm."""
from functools import lru_cache
import card200 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
RUNS=('perspective','perspective','flat','source','source','source','source','source',
      'skip','skip','sky','sky','sky','late','bridge','bridge','bridge','sky')
CLOCKS=((60,45,15,0),(0,60,140,250),(0,90,125,155),(0,0,0,0),
        (0,0,0,0),(0,0,0,0),(0,0,0,30),(30,60,75,90),
        (0,15,29,60),(90,150,168,180),(0,15,29,30),(29,30,40,59),
        (60,80,90,155),(29,30,60,155),(0,29,30,60),(60,70,90,105),
        (105,155,205,250),(60,90,155,250))
CAMS=(0,0,4,1,1,1,2,2,4,4,3,3,4,4,5,5,5,5)
EXTRA={4:(15,45),6:(10,20,40,50),7:(15,45),8:(15,45),
       10:(20,45),11:(1,15,45,59),13:(15,45),15:(15,45),16:(15,45),17:(15,45),
       23:(29,31,59),24:(29,31,59),30:(15,45),31:(55,59),
       35:(29,31),36:(29,31),41:(32,33,34,42,51),42:(29,31),43:(59,),
       44:(22,23,39,49,59),46:(29,31),47:(59,),51:(15,24,45),52:(14,16,24,45),
       53:(15,45),55:(33,45),56:(10,25,45)}
TAGS={'stone':4,'near':5,'far':6,'tray':7,'bar':8,'bridge':9}


@lru_cache(None)
def packed(phase):
    # Send closed geometry, including real cap faces, not projected outlines.
    data=[]
    for piece in model.geometry(phase):
        pts,faces=piece['xyzCm'],piece['faces']
        data.extend((TAGS[piece['kind']],len(pts),len(faces)))
        for pt in pts:
            for q in pt:
                if q*2!=int(q*2):
                    raise ValueError('Vertex needs higher precision')
                data.append(int(q*2))
        for face in faces:
            data.extend((len(face),*face))
    return tuple(data)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    v=VIEWS[i]
    a,b=CLOCKS[v-1][i%3:i%3+2]
    run,cam=RUNS[v-1],CAMS[v-1]
    if i in (7,8,56):
        run,cam='bridge',5
    if i==7:
        a,b=90,140
    clock=(a*(60-tick)+b*tick+30)//60
    f=model.frame(run,clock)
    return dict(id=i,tick=tick,view=v,run=model.CASES.index(run),clock=clock,
                cam=cam,mesh=list(packed(f['phase'])))


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60,*EXTRA.get(i,())})]


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unbound postcard pose')
    return model.frame(model.CASES[row['run']],row['clock'])


def project(cam,x,y,z):
    """Top-left pixel coordinates for the fixed parallel views."""
    from math import cos,radians,sin
    if cam==1:
        a,b=radians(20),radians(40)
        return (530+2.1*(x*cos(a)+(z-180)*sin(a)),
                568-2.1*(y*cos(b)+((z-180)*cos(a)-x*sin(a))*sin(b)))
    if cam==2:
        return 540+1.9*x,536-1.9*(z-180)
    if cam==3:
        return 540+2.85*(x-500),450-2.85*y
    if cam in (4,5):
        a=radians(25 if cam==4 else 68)
        return 540+2.15*(z-200),535+2.15*((x-500)*sin(a)-y*cos(a))
    raise ValueError('Not a parallel view')
