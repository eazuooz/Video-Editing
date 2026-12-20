"""A small sampling bench, independent of any game or proprietary AA algorithm.

Rows run DOWN from zero. The dark wire is a strip on a bright flat background.
Values are blocked fractions in linear light (0 clear, 1 fully covered).
Thickness here is vertical, not measured perpendicular to the slanted strip.
All methods reuse one prescribed view. The 60 Hz clock indexes poses.
"""
from functools import lru_cache

W,H,HZ=12,10,60
STOP,CUT,END=32,41,48
SCENES=('wire','slant','bar')
CENTER=((.5,.5),)
FOUR=((1/8,3/8),(3/8,7/8),(5/8,1/8),(7/8,5/8))
RETAIN=.75


def strip(scene,tick):
    """Camera shifts the projected wire by 1/16 px each tick, holds, then jumps."""
    if scene not in SCENES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a wire, slant or bar and an integer display tick')
    shift=min(tick,STOP)/16+(2 if tick>=CUT else 0)
    origin,slope=(2.5,0.) if scene=='wire' else (1.5,.25)
    return origin+shift,slope,1.5 if scene=='bar' else .5


def _area_below(z,slope):
    # Average clamp(z + slope*x, 0, 1) over the width of a unit cell.
    def primitive(y):
        return 0. if y<=0 else .5*y*y if y<1 else y-.5
    return ((primitive(z+slope)-primitive(z))/slope if slope else
            min(1.,max(0.,z)))


def _cell(line,x,y):
    base,slope,width=line
    z=base+slope*x-y
    a,b=z-width/2,z+width/2
    def hits(pattern):
        # Top edge included, bottom excluded. Edge ties have zero area.
        return [int(a+slope*u<=v<b+slope*u) for u,v in pattern]
    return hits(CENTER)[0],hits(FOUR),_area_below(b,slope)-_area_below(a,slope)


def probe(scene,tick,x,y):
    if type(x)!=int or type(y)!=int or not (0<=x<W and 0<=y<H):
        raise ValueError('Cell outside sample grid')
    line=strip(scene,tick)
    one,hits,exact=_cell(line,x,y)
    return dict(x=x,y=y,one=one,hits=hits,four=sum(hits)/4,exact=exact)


def _grid(fn):
    return tuple(tuple(fn(x,y) for x in range(W)) for y in range(H))


@lru_cache(None)
def _fields(scene,tick):
    line=strip(scene,tick)
    cells=_grid(lambda x,y:_cell(line,x,y))
    one=_grid(lambda x,y:cells[y][x][0])
    four=_grid(lambda x,y:sum(cells[y][x][1])/4)
    exact=_grid(lambda x,y:cells[y][x][2])
    def soften(x,y):
        c=one[y][x]
        neighbors=(one[y][max(0,x-1)],one[y][min(W-1,x+1)],
                   one[max(0,y-1)][x],one[min(H-1,y+1)][x])
        return .5*c+.125*sum(neighbors) if any(v!=c for v in neighbors) else float(c)
    post=_grid(soften)
    history=reset=one
    if tick:
        old=_fields(scene,tick-1)
        def blend(before):
            return _grid(lambda x,y:(1-RETAIN)*one[y][x]+RETAIN*before[y][x])
        # Intentionally naive screen-space history. A known camera cut can
        # invalidate it, but resetting history still leaves the point samples.
        history=blend(old['history'])
        reset=one if tick==CUT else blend(old['reset'])
    return dict(one=one,four=four,exact=exact,post=post,history=history,reset=reset)


def frame(scene,tick):
    base,slope,width=strip(scene,tick)
    arrays={k:[list(row) for row in rows] for k,rows in _fields(scene,tick).items()}
    return dict(scene=scene,tick=tick,origin=base,slope=slope,width=width,**arrays)


def interleave(scene,tick):
    """Toy horizontal reconstruction from two offset half-width point renders.

    Even clocks read even columns. Reusing the previous frame's other columns
    recovers the current *point* grid exactly only when those samples match.
    It is not analytic coverage and does not compensate for motion.
    """
    strip(scene,tick)
    if not tick:
        raise ValueError('A prior frame is required')
    parity=tick%2
    current=_fields(scene,tick)['one']
    previous=_fields(scene,tick-1)['one']
    half=[list(row[parity::2]) for row in current]
    repeat=[[row[x//2] for x in range(W)] for row in half]
    joined=[[current[y][x] if x%2==parity else previous[y][x]
             for x in range(W)] for y in range(H)]
    def misses(data):
        return sum(v!=current[y][x] for y,row in enumerate(data) for x,v in enumerate(row))
    return dict(parity=parity,half=half,repeat=repeat,joined=joined,
                repeatMisses=misses(repeat),joinedMisses=misses(joined))


def report():
    """Numbers for this finite sweep only. Column sums are in dark pixel units."""
    sweep=[_fields('wire',t) for t in range(STOP+1)]
    methods=('one','four','post','history','exact')
    def mass(field):
        return sum(row[0] for row in field)
    def stats(k):
        a=[mass(r[k]) for r in sweep]
        return dict(minimum=round(min(a),8),maximum=round(max(a),8),blank=sum(v==0 for v in a),
                    variation=round(sum(abs(y-x) for x,y in zip(a,a[1:])),8))
    def old_row(t):
        return {k:round(_fields('wire',t)[k][4][0],8) for k in ('one','history','reset','exact')}
    def compare(t):
        d=interleave('bar',t)
        return [d['repeatMisses'],d['joinedMisses']]
    return dict(hz=HZ,grid=[W,H],width=.5,stop=STOP,cut=CUT,end=END,retained=RETAIN,
                moving={k:stats(k) for k in methods},
                rowTwoAtStart={k:sweep[0][k][2][0] for k in methods},
                splitAt8={k:[sweep[8][k][y][0] for y in (2,3)] for k in ('one','four','post','exact')},
                oldRowAtCut=old_row(CUT),oldRowAtEnd=old_row(END),
                barPointErrorsRepeatThenJoined=dict(held=compare(CUT-1),cut=compare(CUT)))
