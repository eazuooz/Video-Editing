"""Normalized motion within a beat. The final edit binds beat boundaries to the recorded words."""
def shot(i,t):
    t=round(max(0,min(1,t)),5)
    if i in (3,4) or 24<=i<=27:view=0
    elif 5<=i<=14:view=1
    elif 15<=i<=19:view=2
    elif 28<=i<=33:view=3
    else:raise ValueError(i)
    def ramp(a=0,b=1):
        u=max(0,min(1,(t-a)/(b-a)))
        return round(u*u*(3-2*u),5)
    key=roll=opening=choose=0
    if view==1:
        if i==7:roll=ramp(0,.72);opening=ramp(.72,1)
        if i in [8,9]:roll=opening=1;key=ramp(0,.8) if i==8 else 1
        if i>=10:key=-ramp(0,.8) if i==10 else -1
        if i==12:roll=ramp(0,.72);opening=ramp(.72,1)
        if i in [13,14]:roll=opening=1
    if i==3:choose=ramp(.08,.82)
    if i==4:choose=1-ramp(.15,.8)
    if i==24:choose=1-ramp(.1,.6)
    if i==26:choose=ramp(.15,.87)
    if i==27:choose=1
    if i in [16,17]:choose=ramp(.1,.72) if i==16 else 1
    if i in [18,19]:choose=1+ramp(.05,.88) if i==18 else 2
    if i==30:choose=ramp(0,.7)
    if i in [31,32,33]:choose=1
    if i==31:roll=ramp(.05,.4) if t<.68 else 0
    return dict(id=i,view=view,t=t,key=key,roll=roll,opening=opening,choose=choose)

def samples():
    return [shot(i,t) for i,ts in [
     (3,[0,1]),(4,[.48,1]),(5,[0]),(6,[1]),(7,[.3,.72,1]),(8,[.4,1]),(9,[1]),
     (10,[0,.45,1]),(11,[1]),(12,[.3,.72,1]),(13,[.5]),(14,[1]),
     (15,[0]),(16,[.35,1]),(17,[1]),(18,[.55,1]),(19,[1]),
     (24,[0,.6,1]),(25,[.4,.65,.75,1]),(26,[0,.45,1]),(27,[1]),
     (28,[1]),(29,[1]),(30,[.35,1]),(31,[0,.25,.5,1]),(32,[1]),(33,[1])
    ] for t in ts]
