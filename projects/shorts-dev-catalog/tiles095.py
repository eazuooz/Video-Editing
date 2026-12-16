"""Small opaque screen-space example. Count color stores, not GPU time or joules."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Face:
    color: str
    corners: tuple[tuple[int,int],tuple[int,int],tuple[int,int]]

    def covers(self, x, y):
        # y increases downwards. Include the top and left edges only.
        a,b,c=self.corners
        for (x0,y0),(x1,y1) in ((a,b),(b,c),(c,a)):
            dx,dy=x1-x0,y1-y0
            twice=dx*(2*y+1-2*y0)-dy*(2*x+1-2*x0)
            if twice<0 or (twice==0 and (dy>0 or (dy==0 and dx<0))):
                return False
        return True


def quad(label, x0, y0, x1, y1):
    if not (0<=x0<x1<=8 and 0<=y0<y1<=8):
        raise ValueError('Expected nonempty rectangle inside an 8 by 8 picture')
    a,b,c,d=(x0,y0),(x1,y0),(x1,y1),(x0,y1)
    return Face(label,(a,b,c)),Face(label,(a,c,d))


def scene(left=2):
    return (*quad('road',0,0,8,8),*quad('paint',3,0,5,8),
            *quad('car',left,2,left+4,6))


def blocks(width):
    if type(width) is not int or width<=0 or 8%width:
        raise ValueError('Use square tiles evenly dividing the view')
    for y in range(0,8,width):
        for x in range(0,8,width):
            yield tuple((i,j) for j in range(y,y+width) for i in range(x,x+width))


def bins(faces,width):
    # This teaching model uses exact pixel coverage instead of bounding rectangles.
    return [tuple(i for i,f in enumerate(faces) if any(f.covers(*p) for p in tile))
            for tile in blocks(width)]


def simulate(faces,width=4,flush_after=()):
    """Paint back to front. Explicit intermediate stores model passes that need to save color."""
    patches=list(blocks(width))
    groups=bins(faces,width)
    log=[]
    for tile,indices in zip(patches,groups,strict=True):
        temp={}
        for i,f in enumerate(faces):
            if i in indices:
                for p in tile:
                    if f.covers(*p):
                        temp[p]=f.color
            # A pass ends globally, even if the last triangle misses this tile.
            if i in flush_after and temp:
                log.append(dict(temp))
        log.append(temp)
    return log


def direct(faces):
    points,=blocks(8)
    return [{p:f.color for p in points if f.covers(*p)} for f in faces]


def image(log):
    return {p:c for group in log for p,c in group.items()}


def stores(log):
    return sum(map(len,log))
