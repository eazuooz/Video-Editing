"""Greenhouse storyboard. A tick indexes one utterance, not measured speech time.

A bit at position t in a domain means tile t is allowed. Thus 1 is an actual
planting bed, 0 is a contradiction. Nothing is silently filled or restarted.
"""
from functools import lru_cache
import mosaic131 as model

CUES = ((3,4,5),(6,7),(8,9,10,11),(12,13,14),(15,16),(17,18),(19,20),
        (21,22,23),(25,26,27),(28,29,30),(31,32,33),(34,35,36),(37,38,39),
        (40,41,42),(43,44,45),(46,47,48),(50,51,52),(53,54))
VIEWS = {i:v for v,cues in enumerate(CUES,1) for i in cues}
# Clockwise corners, then three-way junctions. No rearranging survivors.
RACK = (0,10,5,3,6,12,9,7,14,13,11,15)
MODEL = model.report()
FULL = sum(1 << t for t in model.TILES)
BED, PATH = 1, 1 << model.ROW
TWO = BED | PATH


def domain(options):
    return sum(1 << t for t in options)


def tile(bits):
    return -2 if not bits else bits.bit_length()-1 if bits.bit_count()==1 else -1


def fixed(board):
    return [1 << t for t in board['tiles']]


@lru_cache(None)
def _events(count):
    options = [FULL]*24
    for ev in MODEL['generated']['events'][:count]:
        assert options[ev['cell']]==domain(ev['before'])
        options[ev['cell']] = domain(ev['after'])
    return tuple(options)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and an integer tick in [0,60]')
    v = VIEWS[i]

    def tween(start,end,a=5,b=50):
        return start + round((end-start)*max(0,min(b-a,tick-a))/(b-a))

    def at(start,end,when=20):
        return end if tick>=when else start

    gates, strip = MODEL['gates'],MODEL['strip']
    w,h,clock,focus = 6,4,0,-1
    hot,second = [],[]
    turn,gap,scan,walk = 0,0,0,-1
    if v<=2:
        w,h = 2,1
        turn = tween(0,90) if i==5 else 0
        cells = [PATH,PATH if turn==90 else 1<<5] if v==1 else [BED,BED]
        scan = int(i in (4,7) or (i==5 and turn in (0,90)))
        if i==5:
            hot = [1]
    elif v==3:
        w,h = 4,3
        clock = (3,7,11,12)[i-8]
        first = (0,3,7,11)[i-8]
        cells = [1<<t for t in RACK]
        hot = list(range(first,clock))
    elif v<=7:
        w,h,focus = 3,3,4
        # A placement appears before its consequences. Replay the actual
        # supported domains, not previews interpreted as final tiles.
        stage = 0 if i<14 else at(0,1) if i==14 else 1
        if i==19:
            stage = at(1,2)
        if i==20:
            stage = at(2,3)
        board = model.Board(w,h)
        for j,(cell,t) in enumerate(((3,10),(1,0),(7,0))[:stage]):
            board.pin(cell,t)
            if i!=14 and not (i==15 and tick<12):
                board.propagate()
        cells = [domain(o) for o in board.options]
        if v==6:
            focus = 0 if i==17 else at(0,6,30)
        hot = [4] if focus==4 else [4,focus]
        clock = stage
    elif v==8:
        # The first twenty events set the outer gates and surrounding walls.
        clock = {21:tween(20,21),22:tween(21,42),23:tween(42,79)}[i]
        cells = list(_events(clock))
        if clock>20:
            focus = MODEL['generated']['events'][clock-1]['cell']
            hot = [focus]
    elif 9<=v<=11 or v in (15,16):
        w,h = 8,3
        cells = [domain(o) for o in strip['initial']]
        if v==9:
            gap = tween(600,0) if i==27 else 600
            clock = 0 if i==25 else tween(1,4) if i==26 else 4
            for j in range(clock):
                cells[8+j],cells[15-j] = PATH,BED
            if clock:
                hot = [8,15]
        elif v==10:
            cells = fixed(strip['independent'])
            hot = [15] if i>=29 else []
            focus = 12
            if i==30 and tick>=18:
                cells[focus] = domain(strip['conflict']['after'])
        elif v==11:
            cells[8:12] = fixed(strip['independent'])[8:12]
            clock = 0 if i==31 else at(0,1) if i==32 else tween(1,4)
            for ev in strip['redoEvents'][:clock]:
                cells[ev['cell']+8] = domain(ev['after'])
            hot = list(range(12,12+clock))
        elif v==15:
            coord = MODEL['coordinate']
            cells = fixed(coord)
            second = [BED]*8 + [1<<t for t in coord['separate']] + [BED]*8
            clock = 0 if i==43 else tween(0,4) if i==44 else 4
            for j in range(clock,4):
                second[8+j] = second[12+j] = TWO
            if i==45:
                hot = [13,14]
        else:
            clock = 0 if i==46 else at(0,1) if i==47 else tween(1,8)
            if clock:
                cells[strip['firstCell']] = PATH
                hot = [8]
            for ev in strip['propagation'][:max(0,clock-1)]:
                cells[ev['cell']] = domain(ev['after'])
                hot.append(ev['cell'])
    elif v==17:
        cells = fixed(MODEL['generated'])
        walk = 0 if i==50 else tween(0,420) if i==51 else 420
        if i==52:
            reached = MODEL['generated']['reachable']
            hot = [j for j,b in enumerate(cells) if b!=BED and j not in reached]
    else:
        joined = (v==14 and (i!=40 or tick>=22)) or (i==54 and tick>=14)
        cells = fixed(gates['joined' if joined else 'split'])
        if v==12:
            scan = 0 if i==34 else tween(0,38) if i==35 else 38
        elif v==13:
            walk = tween(0,120) if i==37 else 120
            hot = [8,9] if i==38 else []
        elif v==14:
            hot = [8,9] if i==40 else []
            scan = tween(0,38) if i==41 else 0
            walk = tween(0,300) if i==42 else -1
        else:
            scan = 38 if i==53 else 0
            walk = tween(0,300,16,55) if i==54 else -1
            hot = [8,9]
    return dict(id=i,view=v,tick=tick,clock=clock,w=w,h=h,cells=cells,second=second,
                focus=focus,hot=hot,turn=turn,gap=gap,scan=scan,walk=walk)


_EXTRA = {5:(15,45),15:(10,12),18:(29,),19:(19,20),20:(19,20),
          22:(10,20,40,50),23:(10,20,40,50),26:(18,35),27:(15,45),
          30:(17,18),33:(18,35),35:(15,45),37:(15,45),40:(21,22),
          41:(15,45),42:(14,23,32,41),44:(16,27,39),48:(12,18,24,31,37,44),
          51:(12,18,24,31,37,44),54:(13,14,24,39,47)}
KEYS = ((4,60),(5,30),(5,60),(7,60),(8,60),(9,60),(10,60),(11,60),
        (13,60),(14,60),(16,60),(17,60),(18,60),(19,60),(20,60),(21,60),
        (22,60),(23,60),(26,60),(27,60),(29,60),(30,60),(31,60),(32,60),
        (33,60),(35,30),(36,60),(38,60),(39,60),(40,60),(41,60),(42,60),
        (43,60),(44,60),(45,60),(47,60),(48,30),(48,60),(50,60),(51,30),
        (51,60),(52,60),(53,60),(54,60))


def poses():
    return [pose(i,t) for i in VIEWS for t in sorted({0,30,60,*_EXTRA.get(i,())})]
