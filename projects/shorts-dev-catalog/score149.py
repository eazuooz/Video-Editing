"""A 60 Hz bench clock. Packed pairs are shown in pixel order, least significant pair first."""
import bits149 as model

VIEWS={i:(i if i<51 else i-2)//3 for i in range(3,59) if i not in (51,52)}
CUES=tuple(VIEWS)
KEYS=tuple((i,60) for i in CUES)
EDGE={18:30,23:30,31:20,39:30,42:30,46:30,54:30,57:30,58:30}
EXTRA={5,9,10,11,12,16,19,20,24,26,29,31,37,38,47,58}
SPRITE=bytes(model.sprite())
DATA=model.card(model.NAME)
INDEX=8*32+12
PAIR=DATA[INDEX//4]
COLORS=tuple(int.from_bytes(DATA[i:i+3],'big') for i in range(256,268,3))
# Raw 1080 square, origin at top left. Keep exact card pixels separate from the model.
X,Y,STEP=446,178,16


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or tick not in range(61):
        raise ValueError('Bad firefly cue')
    return dict(id=i,tick=tick,view=VIEWS[i],clock=60*(i-3-2*(i>52))+tick)


def poses():
    result=[]
    for i in VIEWS:
        seq={0,30,60}
        if i in EDGE:
            seq.update((EDGE[i]-1,EDGE[i]))
        if i in EXTRA:
            seq.update((15,45))
        result.extend(pose(i,t) for t in sorted(seq))
    return result


def expected(row):
    i,t=row['id'],row['tick']
    if row!=pose(i,t):
        raise ValueError('Changed phase or scene')
    broken=(i==39 and t>=30) or i in (40,41) or (i==42 and t<30)
    active=i<39 or (i==39 and t<30) or (i==46 and t>=30) or 47<=i<=56 or (i==57 and t<30) or (i==58 and t>=30)
    card=DATA[:-1] if broken else DATA
    try:
        pixels,name=model.read_card(card)
    except ValueError:
        pixels,name=[],None
    if bool(name)==broken:
        raise ValueError('Reader disagrees')
    visible=1024 if active else 0
    if i<=7:
        visible=0
    if i==8:
        visible=t*1024//60
    if i==9:
        visible=t*32//60
    if i==10:
        visible=32+t*992//60
    if i==12:
        visible=300*t//60
    if i in (13,14):
        visible=300
    if i==37:
        visible=4*(256*t//60)
    if i==38:
        visible=1024
    # Need is the proposed byte budget. A rejected second card never replaces the first.
    used=(300 if i<=4 else 300-5*t if i==5 else 0 if i<12 else
          visible if i==12 else 300 if i<15 else 0 if i<26 else
          256*t//60 if i==26 else 256 if i<29 else
          256+3*(4*t//60) if i==29 else 268 if i<31 else
          268+3*(t//20) if i==31 else 277+(2*t//60) if i==32 else len(card))
    need=1024 if i in (13,14) else 558 if (i==54 and t>=30 or i==55) else used
    swatches=(0 if i<15 or broken or not active else 1 if i==15 else
              1+3*t//60 if i==16 else 2 if i==18 else 4)
    bits=(1 if i==18 else 2 if 19<=i<=26 else 0)
    sample=(i==23 and t>=30 or 24<=i<=26)
    return dict(visible=visible,used=used,need=need,swatches=swatches,bits=bits,sample=int(sample),
                packed=PAIR,valid=int(bool(name)),lit=int(active),stored=int(i>=32 and used==len(DATA)),
                match=sum(a==b for a,b in zip(pixels,SPRITE)),nameBytes=len(card)-270)


def grid(row):
    s=expected(row)
    n=s['visible']
    src=SPRITE if row['id']<37 else bytes(model.read_card(DATA)[0])
    return bytes(a+1 for a in src[:n])+bytes(1024-n)


def inks(row):
    state=expected(row)
    if state['sample']:
        return tuple((PAIR>>(j*2)) & 3 for j in range(4))
    return tuple(range(state['swatches']))
