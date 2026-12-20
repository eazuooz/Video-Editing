"""Ink a projected, original key tag on a discrete square grid.

The contact sheet keeps the same drawing and changes only the offset of
each dark copy. Buffer size is logical pixels, not a GPU time measurement.
"""
FPS=60
SIZE=40
TWO=((-1,-1),(1,1))
FOUR=((-1,0),(1,0),(0,-1),(0,1))
CASES=('single','double','miss','fixed','far','wide','wrong','recompute')


def shape(far=False):
    """Vertical key with a square hole and two teeth, seen orthographically."""
    def key(x,y):
        bow = 10<=x<30 and 6<=y<19 and not (16<=x<24 and 10<=y<15)
        stem = 17<=x<21 and 19<=y<34
        tooth = 21<=x<28 and (24<=y<27 or 31<=y<34)
        return bow or stem or tooth
    scale=2 if far else 1
    return frozenset((x,y) for y in range(SIZE) for x in range(SIZE)
                     if key((x-20)*scale+20,(y-20)*scale+20))


def move(image,dx,dy):
    return frozenset((x+dx,y+dy) for x,y in image if 0<=x+dx<SIZE and 0<=y+dy<SIZE)


def passes(case):
    if case not in CASES:
        raise ValueError('Invalid pass sequence')
    if case=='single':
        return TWO[:1]
    if case=='fixed':
        return FOUR
    if case=='wide':
        return tuple((3*x,3*y) for x,y in TWO)
    return TWO


def frame(case,tick):
    if type(tick)!=int or not 0<=tick<=180:
        raise ValueError('Tick outside three second sample')
    offsets=passes(case)
    key=shape(case=='far')
    target=set.union(*(set(move(key,x,y)) for x,y in FOUR))-key
    order=['ink']*len(offsets)
    order.insert(0 if case=='wrong' else len(order),'face')
    count=min(len(order),1+tick*len(order)//150)
    ink=set()
    face=set()
    index=0
    transforms=1
    projected=key
    for action in order[:count]:
        if case=='recompute' and (index or face):
            projected=shape()
            transforms+=1
        if action=='face':
            face.update(projected)
            ink.difference_update(projected)
        else:
            pixels=move(projected,*offsets[index])
            ink.update(pixels)
            face.difference_update(pixels)
            index+=1
    missing=target-ink
    extras=ink-target-key
    def pack(points):
        return [y*SIZE+x for x,y in sorted(points,key=lambda q:(q[1],q[0]))]
    return dict(case=case, tick=tick, steps=order[:count], ink=pack(ink), paint=pack(face),
                expected=len(target), holes=pack(missing), extras=pack(extras),
                overwritten=len(ink&key), inkOffsets=[list(p) for p in offsets[:index]],
                transforms=transforms, calls=count,
                markGaps=case=='miss' and tick>=150)


def report():
    result={}
    for mode in CASES:
        end=frame(mode,180)
        result[mode]={k:len(v) if k in ('ink','paint','holes','extras') else v
                      for k,v in end.items() if k not in ('tick','case')}
    return dict(fps=FPS,width=SIZE,examples=result,
                target='One pixel out, four axial neighbours. Diagonal copies are not exact.',
                reuse='CPU model counts constructions of the projected key mask, not actual GPU work.',
                timingMeasured=False,claimsStudioCode=False)
