"""028. Metres and model seconds are independent of the edited playback duration."""
def shot(i, t):
    t = min(max(t, 0.), 1.)
    smooth = t*t*(3 - 2*t)
    if 3 <= i <= 9:
        view = 0
        second = {3:0.,4:20*t,5:0.,6:0.,7:0.,8:25*t,9:25.}[i]
    elif 10 <= i <= 16:
        view = 1
        second = {10:0.,11:4*t,12:4+3*t,13:7.,14:7.,15:7.,16:7+18*t}[i]
    elif 20 <= i <= 26:
        view = 2
        second = {20:0.,21:25*t,22:2.,23:2+10*t,24:2.,25:2+4*t,26:6+16*t}[i]
    elif 27 <= i <= 32:
        view = 3
        second = 0. if i<29 else 20*t if i==29 else 20.
    else:
        raise ValueError(i)
    return dict(id=i,view=view,t=round(t,7),sec=round(second,7),
                hill=round(smooth if i==5 else float(i>=6),7),
                bend=round(smooth if i==6 else float(i>=7),7),
                narrow=round(smooth if i==13 else float(i>=14),7),
                shift=round(smooth if i==24 else float(i>24),7),
                stretch=round(1-.4*smooth if i==32 else 1.,7))

def samples():
    rows=[]
    for i in [*range(3,17),*range(20,33)]:
        at=[0.,.5,1.]
        if i==12:
            at.extend((f/60-4)/3 for f in (320,321,322))
        if i==16:
            at.extend((f/60-7)/18 for f in (509,510,511))
        if i in (4,8,23,25,26,29):
            at.append(.25)
        rows.extend(shot(i,t) for t in sorted(at))
    assert len(rows)==93
    return rows
