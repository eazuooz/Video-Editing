"""Single pose function shared by the native pilot and full-size capture."""
def pose(i,t,frame=0):
    assert 4<=i<=42 and i not in (17,18) and 0<=t<=1
    view=(1 if i<=6 else 2 if i<=10 else 3 if i<=13 else 10 if i<=16 else 4 if i<=22
          else 5 if i<=30 else 6 if i<=32 else 7 if i==33 else 8 if i<=35 else 9)
    mode=0
    x,z,turn,eye,alpha=1.02,2.,0.,0.,t
    if i in (4,14):x=-.49+1.51*t
    if i in (5,15):x=1.02+1.75*t
    if i in (6,7,8,16):x=2.77
    if i==9:x=2.77-1.55*t;turn=180.
    if i==10:x=1.22;z=2-1.3*t;turn=90.
    if i in (11,12,13):x=1.22
    if i in (21,22):mode=1
    if i in (23,24,25,26,29,30):x=.57
    if i in (27,28):
        # The two panels show an identical instant. The right one holds each even frame.
        # At cue 28 freeze the pair at an odd instant, no slowdown of game footage.
        k=25 if i==28 else min(25,frame)
        x=.09+.033*(k%36)
        prior=.09+.033*((k-k%2)%36)
    if i==31:mode=min(5,int(6*t))
    if i==32:mode=5
    if i==33:eye=-.29+.58*t
    if i==34:x=-1.53+2.55*t
    if i==35:eye=-.6+1.2*t
    if i==39:x=.27+.63*t;z=.6;mode=6
    if i==40:x=1.02+1.75*t
    if i in (41,42):x=2.77
    def phase(u):
        return round(((u+.49+(2.-z)*.44)/1.28)%1,6)
    prev=prior if i in (27,28) else x
    return dict(id=i,t=round(t,6),view=view,mode=mode,x=x,z=z,turn=turn,step=phase(x),eye=eye,alpha=alpha,
                prev=prev,oldStep=phase(prev))

def samples():
    rows=[]
    for i in range(4,43):
        if i in (17,18):continue
        for t in ([0,.5,1] if i in (4,5,7,9,10,14,15,27,31,33,34,35,37,39,40,42) else [.5]):
            rows.append(pose(i,t,int(t*25)))
    return rows
