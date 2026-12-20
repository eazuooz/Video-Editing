"""Wave motion in our reed lane. Metres, seconds and triangle counts for the candidate Unity demo."""
from math import cos,pi
from dataclasses import dataclass

# Linear, periodic texture samples. A crest is at u=0 on the first row.
def texel(col,row=0):
    return (1+cos(2*pi*(col%256)/256+.36*row))*.5

def texture(x,z,sec,speed=2.0):
    # Point along x. Rows sampled here are at z=0..7.
    t=(x-speed*sec)*32
    i=int(t//1)
    return (1-(t-i))*texel(i,z)+(t-i)*texel(i+1,z)

def stem(x,z,sec,segments=4,mode='wind',speed=2.0):
    if mode not in ('wind','uniform','independent') or segments not in (1,2,4):
        raise ValueError('Unknown motion or ribbon')
    if mode=='independent':
        offset=((x*37+z*103)*19%256)/32
    elif mode=='uniform':
        offset=0
    else:
        offset=x
    strength=texture(offset,0 if mode!='wind' else z,sec,speed)
    out=[]
    for i in range(segments+1):
        t=i/segments
        out.append((x+.40*strength*t*t,t,z))
    return out

@dataclass(frozen=True)
class Plot:
    segments:int
    visible:bool=True

def budget(plots):
    return dict(groups=sum(p.visible for p in plots),
        blades=64*sum(p.visible for p in plots),
        triangles=sum(128*p.segments for p in plots if p.visible))

def layouts():
    fields=[Plot(4)]*4
    lod=fields[:2]+[Plot(1),Plot(1)]
    return [budget(batch) for batch in (fields,lod,lod[:3]+[Plot(1,False)])]

def report():
    return dict(crest=[[round(stem(x,0,sec)[-1][0]-x,4) for x in (0,2,4)] for sec in (0,1,2)],
                middle=stem(0,0,0)[2],tip=stem(0,0,0)[4],geometry=layouts())

if __name__=='__main__':
    print(report())
