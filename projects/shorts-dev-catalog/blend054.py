"""Linear RGB lesson in a bounded 0..1 render target. No tone mapping."""
from math import isfinite

def channel(x):
    if not isfinite(x) or not 0<=x<=1:
        raise ValueError(x)
    return x

def combine(mode,back,front,opacity=1):
    """Return the value written into an opaque target for a single colour component."""
    a,b,u=map(channel,(back,front,opacity))
    if mode=='alpha':
        return (1-u)*a+u*b
    if u!=1:
        raise ValueError('The comparison uses full strength outside the alpha demonstration.')
    if mode=='add':
        return min(1,a+b)
    if mode=='multiply':
        return a*b
    if mode=='screen':
        return 1-(1-a)*(1-b)
    raise ValueError(mode)

def triplet(mode,back,front,opacity=1):
    if len(back)!=3 or len(front)!=3:raise ValueError('RGB expected')
    return tuple(combine(mode,b,f,opacity) for b,f in zip(back,front,strict=True))

def encode(rgb):
    return tuple(int(channel(v)*255+.5) for v in rgb)

def along(mode,back,fronts):
    value=back
    for layer in fronts:
        value=triplet(mode,value,layer)
    return value

def experiment():
    lights=[(1,0,0),(0,1,0),(0,0,1)]
    inks=[(0,1,1),(1,0,1),(1,1,0)]
    return dict(lights=along('add',(0,0,0),lights),inks=along('multiply',(1,1,1),inks),
                onDark=combine('add',.2,.4),onBright=combine('add',.9,.4),
                dim=combine('alpha',.9,.4,.5),screen=combine('screen',.9,.4),
                darkShade=combine('multiply',.2,.5),brightShade=combine('multiply',.9,.5))
