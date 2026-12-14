"""One clock drives hinge angle, trajectory, graph cursor, ball and handles."""
import easing055 as curve

SCENES = [(3,4,5,6),(7,8),(11,12,13,14,15),(16,17,18,19,20),
          (23,24,25,26,27,28,29),(32,33,34,35,36),(37,38,39),
          (42,43,44,45,46),(47,48,49,50)]
VIEWS = {i:v for v,seq in enumerate(SCENES,1) for i in seq}
GAME = set(range(1,53))-set(VIEWS)
ENDS = {seq[-1] for seq in SCENES}
TICKS = {i:48 for i in VIEWS}
TICKS.update({3:96,7:66,8:66,11:72,14:72,18:72,20:72,23:72,27:72,
              36:66,37:66,39:66,43:72,44:72,45:72,49:72})
# Only the two simultaneously opening lids must run for this exact number of frames.
CLOCK = {3}
STEADY,SMOOTH,SOFTER,BOUNCE,CUBIC,BEZIER = range(6)
CURVES = [curve.steady,curve.smooth,curve.smoother,curve.bounce,curve.cubic,curve.bezier]

def span(i):
    return (0,TICKS[i])

def progress(i,t):
    if i in (4,5,15,16):
        return .75+.25*t
    if i in (6,19,29,32,46):
        return 1.
    if i in (17,24,25,26,27,28):
        return .25*t if i in (17,24,27) else .25
    if i in (12,13):
        return .5 if i==12 else t
    if i==33:
        return t*4/11
    if i==34:
        return (4+4*t)/11
    if i==35:
        return (8+2*t)/11
    if i==38:
        return (4+4*t)/11
    if i==45:
        return .5
    if i==50:
        return .25
    return t

def models(i):
    v=VIEWS[i]
    if v==1:return [STEADY,SMOOTH]
    if i==7:return [BOUNCE]
    if i==8:return [SMOOTH,SOFTER,BOUNCE,CUBIC]
    if v==3:return [STEADY]
    if v==4:return [SMOOTH]
    if v==5:return [SMOOTH,SOFTER]
    if v in (6,7):return [BOUNCE]
    if v==8:return [STEADY,CUBIC]
    return [CUBIC,BEZIER]

def pose(i,tick):
    if i not in VIEWS or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    t=tick/TICKS[i]
    x=progress(i,t)
    h=1/3 if i<49 else curve.HANDLE if i>49 else 1/3+(curve.HANDLE-1/3)*curve.smooth(t)
    def value(mode):
        return curve.bezier(x,h) if mode==BEZIER else CURVES[mode](x)
    modes=models(i)
    return dict(id=i,tick=tick,view=VIEWS[i],u=round(t,7),elapsed=round(x,7),
                handle=round(h,7),modes=modes,open=[round(value(m),7)for m in modes])

def testposes():
    for i,d in TICKS.items():
        samples={0,d//4,d//2,3*d//4,d}
        if i in (3,7,8,14,18,27,34,35,36,37,38,39,44,49):
            samples.update(range(0,d,6))
        if i in (7,8,36,37,39):
            samples.update((24,36,48,54,60,63))
        for n in sorted(samples):
            yield pose(i,n)
