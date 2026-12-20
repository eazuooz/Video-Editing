"""Cues for a night-train pane. Physical ticks are distinct from editorial phases."""
import window188 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
FLAT,WALLS,PAINT,SOLID,DARK=range(5)
CLOCKS=((0,30,45,60),(0,0,0,0),(0,0,60,90),(0,10,20,0),
        (0,0,45,60),(0,0,0,0),(0,0,60,90),(90,90,180,270),
        (360,360,420,540),(0,0,0,0),(0,30,45,60),(0,20,20,0),
        (0,18,24,30),(0,0,60,60),(0,0,36,40),(40,41,41,46),
        (46,60,60,60),(0,20,40,60))
SCENES=(SOLID,DARK,FLAT,WALLS,PAINT,WALLS,WALLS,WALLS,WALLS,WALLS,WALLS,
        SOLID,SOLID,PAINT,SOLID,SOLID,SOLID,SOLID)
EXTRA={3:(10,45),4:(15,45),5:(10,50),8:(29,31),10:(15,45),11:(5,35),
       13:(15,45),14:(10,50),16:(12,47),17:(4,42),20:(20,40),22:(15,45),
       23:(1,20,40),25:(20,40),26:(17,40),28:(15,45),29:(8,22,40,55),
       30:(5,24,45),31:(20,40),32:(13,53),37:(19,20,39,40),
       41:(15,45),43:(15,45),46:(15,45),47:(15,45),
       48:(29,31),50:(10,45),51:(5,55),54:(20,40),55:(15,45),56:(20,45)}


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    view=VIEWS[i]
    a,b=CLOCKS[view-1][i%3:i%3+2]
    scene=FLAT if i==8 and tick>=30 else SCENES[view-1]
    template=(tick//20)%3 if i==37 else 0
    probe=round(-84+168*((i-30)*60+tick)/180) if view==10 else 0
    clock=(a*(60-tick)+b*tick+30)//60
    if view in (5,14):
        probe=clock
    return dict(id=i,tick=tick,view=view,scene=scene,clock=clock,
                layout=template,probe=probe)


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60,*EXTRA.get(i,())})]


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unbound pane pose')
    if row['scene']==DARK:
        return None
    return model.frame(model.CASES[row['scene']],row['clock'],row['layout'])


def panels(row):
    """Pixels from top left, pane centimeters Y up. Each is an independent view."""
    def panel(cx,cy,w,h,scene,layout=0,x=0,y=0,scale=0):
        return (cx,cy,w,h,scene,layout,x,y,scale or w/200)
    v=row['view']
    result=[panel(540,422,800,480,row['scene'],row['layout'])]
    if v in (1,12):
        result.extend(panel(222+146*k,794,130,78,SOLID,j) for k,j in enumerate(model.LAYOUT))
    elif v in (15,16):
        result.append(panel(572,804,700,180,SOLID,0,row['clock'],0,100))
    elif v==18:
        result.extend((panel(354,804,340,204,FLAT),panel(790,804,340,204,PAINT)))
    return result


def plan(row):
    """Cross-section under the enlarged pane. A 2D diagram with unequal axes."""
    if row['view'] in (1,2,11,12,15,16,17,18):
        return None
    f=frame(row)
    active=row['view']==9
    eye=f['eyeCm'][1 if active else 0]
    x=row['probe']
    hit=model.sample(f['case'],f['eyeCm'],(x,0))['xyzCm']
    def project(depth,offset):
        return [544+1.55*depth,802+(-1 if active else 1)*offset*.515]
    return [project(-240,eye),project(0,x),project(hit[2],hit[1 if active else 0])]
