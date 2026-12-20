"""Independent byte, RGB, position, area and model visibility checks for the card reader."""
from base64 import b64decode
from math import isclose

import score149 as score


def expected(row):
    state=score.expected(row)
    assert 0<=state['used']<=300 and state['need']>=state['used']
    assert state['lit'] or not state['visible']
    assert state['match']==1024*state['valid']
    return state


def portions(row,s):
    n=s['used']
    if row['id']<15:
        return n,0,0,0
    parts=[min(n,256),min(max(0,n-256),12),min(max(0,n-268),s['nameBytes'])]
    return *parts,n-sum(parts)


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i
    assert report_model==score.model.report()
    s=expected(row)
    assert trace['state']==s and trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,90]
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1.e-5)
    card=b64decode(trace['card'],validate=True)
    assert card==(score.DATA if s['valid'] else score.DATA[:-1])
    pixels,safe=trace['pixels'],trace['safe']
    assert len(pixels)==len(safe)==32 and sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(0<=a<=b for a,b in zip(safe,pixels))
    cells=b64decode(trace['cells'],validate=True)
    rgb=b64decode(trace['rgb'],validate=True)
    assert len(cells)==1024 and len(rgb)==3072
    grid=score.grid(row)
    palette=(0x263d54,*score.COLORS)
    bad=[j for j,tag in enumerate(grid)
         if cells[j]!=tag or int.from_bytes(rgb[3*j:3*j+3],'big')!=palette[tag]]
    flags=[]
    if bad:
        flags.append([i,'Tile or RGB mismatch',len(bad),bad[:8]])

    def coverage(tag,n,exact=False):
        a=pixels[tag]
        if a!=safe[tag] or a<n or ((not n or exact) and a!=n):
            flags.append([i,'Area or clipping',tag,a,safe[tag],n])
        if a and not (28<=trace['left'][tag]<=trace['right'][tag]<1052 and
                      150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Unsafe bounds',tag])
    def box(tag,edges):
        result=tuple(trace[k][tag] for k in ('left','top','right','bottom'))
        if result!=edges:
            flags.append([i,'Shifted geometry',tag,result,edges])

    inks=score.inks(row)
    for k in range(4):
        tag=k+1
        amount=grid.count(tag)
        coverage(tag,amount*256,True)
        if amount:
            js=[j for j,num in enumerate(grid) if num==tag]
            xs=[score.X+j%32*16 for j in js]
            ys=[score.Y+j//32*16 for j in js]
            box(tag,(min(xs),min(ys),max(xs)+15,max(ys)+15))
        w=48 if s['bits'] else 118
        coverage(k+5,w*58 if k<len(inks) else 0,True)
        if k<len(inks):
            x=467+157*k-(36 if s['bits'] else 0)
            box(k+5,(x-w//2,722,x+w//2-1,779))
    bits=[(v>>shift)&1 for v in inks for shift in range(s['bits'])]
    coverage(9,bits.count(0)*(24*48-10*34),True)
    coverage(10,bits.count(1)*384)
    for tag,n in enumerate((3700,4600,4600,1150),11):
        coverage(tag,n*s['lit'])
    for k,x in enumerate((128,298)):
        coverage(15+k,2500)
        coverage(17+k,126*52,True)
        box(17+k,(x-63,734,x+62,785))
        if abs(trace['left'][15+k]+trace['right'][15+k]+1-2*x)>48:
            flags.append([i,'Shifted box',k])
    start=90
    for tag,n in enumerate(portions(row,s),19):
        coverage(tag,3*n*40,True)
        if n:
            box(tag,(start,840,start+3*n-1,879))
        start+=3*n
    coverage(23,500 if s['need']>300 else 0)
    coverage(24,3200 if not s['valid'] else 0)
    coverage(25,(64*10+12*16)*2*s['sample'],True)
    coverage(26,8*max(12,600*row['tick']//60) if row['id']==24 else 4800 if row['id'] in (25,26) else 0,True)
    coverage(27,260 if row['id']==35 else 0)
    cursor=row['id'] in (28,29)
    coverage(28,1008 if 18<=row['id']<=22 or cursor else 0,True)
    for k in range(3):
        level=(score.COLORS[min(3,row['tick']//15)]>>(16-8*k)) & 255
        coverage(29+k,12*level if cursor else 0,True)
    states=[0xfffae7 if lit else 0x101f32 for lit in (s['stored'],s['lit'])]
    if trace['switches']!=states:
        flags.append([i,'Storage or encounter switch'])
    actual=[score.COLORS[k] for k in inks]+[0x102137]*(4-len(inks))
    if trace['paints']!=actual:
        flags.append([i,'Color key'])
    digits=[-1]*8
    for j,v in enumerate(inks):
        if s['bits']:
            digits[2*j+1]=v&1
        if s['bits']==2:
            digits[2*j]=v>>1
    if trace['digits']!=digits:
        flags.append([i,'Bit order'])
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],state=s,
                tileErrors=len(bad),visiblePixels=safe[1:28],gaugeBytes=sum(safe[19:23])/120),flags


def comparisons(ids,trace,hashes,flags):
    def take(i,t=60):
        return trace[ids[i,t]]
    def picture(i):
        return take(i)['rgb']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Camera orientation changed')
    if not picture(11)==picture(38)==picture(47)==picture(56)==picture(58):
        flags.append('Card changed after reading')
    if picture(44)!=picture(57) or picture(45)==picture(47) or picture(13)==picture(11):
        flags.append('Visibility or capacity example absent')
    if take(45)['card']!=take(47)['card'] or take(57)['card']!=take(58)['card']:
        flags.append('Encounter switch edited the card')
    for i in (5,9,10,12,16,23,24,26,29,31,37,39,42,46,54,57,58):
        if len({hashes[f'{ids[i,t]:05}.png'] for t in (0,30,60)})<2:
            flags.append([i,'Missing motion'])
    return dict(shown=[take(i)['state']['visible'] for i in (11,13,38,45,47)],
                byteBudget=[take(i)['state']['used'] for i in (26,29,31,32,35)],
                nameBytes=[take(i)['state']['nameBytes'] for i in (38,40,42)],
                valid=[take(i)['state']['valid'] for i in (38,40,42)],
                request=[take(i)['state']['need'] for i in (53,54)],
                switch=[take(i)['state']['lit'] for i in (45,47,57,58)])
