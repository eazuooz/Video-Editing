"""Two synthetic seven-by-seven islands. A deliberately tiny classroom generator.

Every call is visible. Terrain uses the first two draws, followed by two
placements on dry cells. The coordinate variant isolates the two streams but
cannot prevent collisions between arbitrary coordinates in a 100-state toy.
No commercial game's generation or file format is assumed.
"""

HZ,END,STEP=60,120,15
SEED=17
MUL,ADD,MOD=21,17,100
COORDS={'A':(0,0),'B':(1,0)}
CASES=('shared','reverse','split','split_reverse','swap')
COMPASS=('north','east','south','west')
RING=((0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1))
SITES=((-1,2),(1,2),(2,1),(2,-1),(1,-2),(-1,-2),(-2,-1),(-2,1))


def _check(value):
    if type(value)!=int or not 0<=value<MOD:
        raise ValueError('Expected an integer seed from 0 to 99')


def draw(state):
    _check(state)
    return (MUL*state+ADD)%MOD


def local_seed(seed,x,z):
    _check(seed)
    if type(x)!=int or type(z)!=int:
        raise ValueError('Expected integer island coordinates')
    return (seed+37*x+53*z)%MOD


def _land(direction,peak):
    """The common 21-cell core has three more cells on one edge, +Z north."""
    dx,dz=RING[2*direction]
    lip=[(3*dx+k*dz,3*dz-k*dx) for k in (-1,0,1)]
    area={(x,z) for x in range(-2,3) for z in range(-2,3) if abs(x)+abs(z)<=3}
    area.update(lip)
    def level(x,z):
        if peak is None:
            return 1
        return 1+max(0,2-abs(x-peak[0])-abs(z-peak[1]))
    cells=[[x,z,level(x,z)] for x,z in sorted(area)]
    slots=[list(site) for site in (*SITES,lip[0],lip[-1])]
    return cells,slots


def _island(coord,initial,calls):
    names=[r['use'] for r in calls]
    values=[r['value'] for r in calls]
    side=values[0]//25 if values else None
    peak=RING[values[1]%8] if len(values)>=2 else None
    cells,slots=_land(side,peak) if side is not None else ([],[])
    island=dict(coord=list(coord),seed=initial,draws=values,uses=names,
                shore=COMPASS[side] if side is not None else None,
                peak=list(peak) if peak else None,cells=cells,slots=slots,tree=None,enemy=None)
    heights={(x,z):h for x,z,h in cells}
    used=set()
    for role,value in zip(names[2:],values[2:],strict=True):
        proposed=value//10
        slot=(proposed+1)%10 if proposed in used else proposed
        used.add(slot)
        x,z=slots[slot]
        island[role]=dict(proposed=proposed,slot=slot,x=x,z=z,level=heights[x,z])
    return island


def frame(case,tick,seed=SEED):
    """Read-only state after floor(tick/15) calls, in fixed A-left, B-right slots.

    The delay is explanatory playback, independent of generation cost.
    The 'swap' control changes the two object calls within each island only.
    """
    _check(seed)
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected an island case and a tick from 0 to 120')
    split=case in ('split','split_reverse')
    order=['B','A'] if case in ('reverse','split_reverse') else ['A','B']
    roles=['shore','peak']+(['enemy','tree'] if case=='swap' else ['tree','enemy'])
    calls=[]
    islands={}
    state=seed
    for name in order:
        coord=COORDS[name]
        if split:
            state=local_seed(seed,*coord)
        start=len(calls)
        initial=state if split or name==order[0] or tick>=4*STEP else None
        for role in roles:
            if len(calls)==tick//STEP:
                break
            raw=state*MUL+ADD
            result=draw(state)
            calls.append(dict(number=len(calls)+1,island=name,use=role,before=state,
                              raw=raw,value=result,digits=f'{result:02}'))
            state=result
        islands[name]=_island(coord,initial,calls[start:])
    return dict(case=case,tick=tick,seed=seed,order=order,split=split,calls=calls,
                islands={k:islands[k] for k in COORDS})


def compare(a,b):
    """Compare coordinates, not the order in which the rows were generated."""
    def grid(island):
        return {(x,z):h for x,z,h in island['cells']}
    def location(obj):
        return None if obj is None else (obj['x'],obj['z'],obj['level'])
    left,right=grid(a),grid(b)
    return dict(terrain=sum(left.get(k)!=right.get(k) for k in left.keys()|right.keys()),
                tree=location(a['tree'])!=location(b['tree']),
                enemy=location(a['enemy'])!=location(b['enemy']))


def report():
    rows={k:frame(k,END) for k in CASES}
    rows['nextSeed']=frame('shared',END,SEED+1)
    def summary(a):
        return {k:a[k] for k in ('seed','draws','uses','shore','peak','tree','enemy')}
    def difference(k,ref='shared'):
        return {j:compare(rows[ref]['islands'][j],rows[k]['islands'][j]) for j in COORDS}
    first=rows['shared']['islands']['A']
    return dict(hz=HZ,end=END,step=STEP,seed=SEED,mul=MUL,add=ADD,mod=MOD,
                first=rows['shared']['calls'][:4],grid=7,land=len(first['cells']),
                slots=first['slots'],coordinates={k:list(v) for k,v in COORDS.items()},
                localWeights=[37,53],
                worlds={k:{j:summary(a) for j,a in row['islands'].items()} for k,row in rows.items()},
                changed=dict(order=difference('reverse'),objects=difference('swap'),
                             isolated=difference('split_reverse','split'),seed=difference('nextSeed')),
                scope='Toy integers. Coordinates can collide. Reproduction requires the same rules and call order.')
