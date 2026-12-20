"""138. Pocket watershed, an independent model for a miniature hill map.

Cells are x + W*z, starting in the southwest. One cell is one metre, +z
points away from the camera. All decisions use integers. Display coordinates
and time are separate from generation. No game data or player statistics.
"""
from heapq import heappop, heappush

W,H,N=21,15,5
COUNT=W*H
HZ=60
SEED=332
VERSION='pocket-watershed-1'
MIN_GAP,BOSS_GAP,TREASURE_GAP=5,10,8
SPRING=2*W+16
BIOMES=('marsh','meadow','pine')
# A periodic drift in quarters of a cell. At full bend either axis can
# move by at most 1.25 cells. Even together they cannot move a sample at
# a centre beyond half of MIN_GAP. The centres themselves stay still.
WAVE=(0,2,4,5,5,4,2,0,-2,-4,-5,-5,-4,-2)
SCALE=4*HZ
MASK=(1<<64)-1


def seed_bytes(seed):
    if type(seed)!=int or not 0<=seed<=MASK:
        raise ValueError('Seed must be an unsigned 64-bit integer')
    return seed.to_bytes(8,'big')


class Stream:
    """Fixed integer recurrence and scaling. No dependence on global randomness."""
    def __init__(self,seed):
        self.state=int.from_bytes(seed_bytes(seed),'big')

    def draw(self,n):
        if type(n)!=int or n<1:
            raise ValueError('Need at least one option')
        self.state=(self.state*6364136223846793005+1442695040888963407)&MASK
        return (self.state*n)>>64


def coord(c):
    if type(c)!=int or not 0<=c<COUNT:
        raise ValueError('Cell outside atlas')
    return [c%W,c//W]


def d2(a,b):
    return (a%W-b%W)**2+(a//W-b//W)**2


def neighbours(c):
    x,z=coord(c)
    if z: yield c-W
    if x: yield c-1
    if x+1<W: yield c+1
    if z+1<H: yield c+W


def accept(sites,c):
    """The nearest prior centre is logged even when this attempt fails."""
    coord(c)
    i=min(range(len(sites)),key=lambda j:(d2(c,sites[j]),j),default=-1)
    distance=d2(c,sites[i]) if i>=0 else None
    return dict(cell=c,nearest=i,distance2=distance,
                accepted=i<0 or distance>=MIN_GAP**2)


def scatter(stream,limit=256):
    sites,attempts=[],[]
    for _ in range(limit):
        cell=2+stream.draw(W-4)+W*(2+stream.draw(H-4))
        attempt=accept(sites,cell)
        attempts.append(attempt)
        if attempt['accepted']:
            sites.append(cell)
            if len(sites)==N:
                return sites,attempts
    raise ValueError('Not enough separated centres within the attempt budget')


def query(cell,phase,bend=HZ):
    """Return integer query coordinates in 1/240-cell units, no border wrap."""
    if type(bend)!=int or not 0<=bend<=HZ:
        raise ValueError('Bend must be 0..60')
    x,z=coord(cell)
    return [x*SCALE+bend*WAVE[(z+phase[0])%len(WAVE)],
            z*SCALE+bend*WAVE[(x+phase[1])%len(WAVE)]]


def nearest(sites,cell,phase=(0,0),bend=0):
    if not sites:
        raise ValueError('No centres')
    x,z=query(cell,phase,bend)
    ds=[(x-(c%W)*SCALE)**2+(z-(c//W)*SCALE)**2 for c in sites]
    best=min(ds)
    ties=[i for i,s in enumerate(ds) if s==best]
    return ties[0],ties


def partition(sites,phase=(0,0),bend=0):
    if not sites or len(set(sites))!=len(sites):
        raise ValueError('Expected distinct centres')
    for c in sites:
        coord(c)
    owner,ties=[],[]
    for c in range(COUNT):
        i,t=nearest(sites,c,phase,bend)
        owner.append(i)
        if len(t)>1:
            ties.append([c,t])
    return dict(owner=owner,ties=ties,borders=borders(owner))


def borders(owner):
    """Each border is one pair of face neighbours. No diagonal or outer links."""
    if len(owner)!=COUNT:
        raise ValueError('Wrong grid size')
    return [[a,b] for a in range(COUNT) for b in neighbours(a)
            if a<b and owner[a]!=owner[b]]


def adjacency(owner):
    return [list(pair) for pair in sorted({tuple(sorted((owner[a],owner[b])))
                                           for a,b in borders(owner)})]


def connected(sites,owner):
    if len(owner)!=COUNT or set(owner)!=set(range(len(sites))):
        return False
    for i,c in enumerate(sites):
        if owner[c]!=i:
            return False
        found={c}
        todo=[c]
        while todo:
            for b in neighbours(todo.pop()):
                if owner[b]==i and b not in found:
                    found.add(b)
                    todo.append(b)
        if len(found)!=owner.count(i):
            return False
    return True


def solve(count,edges,spring):
    """First valid biome in fixed order, chronological backtracking on conflict."""
    if type(count)!=int or count<1 or type(spring)!=int or not 0<=spring<count:
        raise ValueError('Invalid spring region')
    adj=[set() for _ in range(count)]
    for a,b in edges:
        if not 0<=a<b<count:
            raise ValueError('Use ordered distinct zone pairs')
        adj[a].add(b)
        adj[b].add(a)
    zones=[None]*count
    events=[]
    def visit(i):
        if i==count:
            return True
        options=BIOMES[:1] if i==spring else BIOMES
        choices=[v for v in options if all(zones[j]!=v for j in adj[i])]
        def log(kind):
            events.append(dict(action=kind,zone=i,options=list(choices),zones=zones.copy()))
        if not choices:
            log('blocked')
        for val in choices:
            zones[i]=val
            log('place')
            if visit(i+1):
                return True
            zones[i]=None
            log('undo')
        return False
    ok=visit(0)
    return dict(solution=zones if ok else None,events=events)


def markers(sites,stream):
    """One site per landmark. Compare squared distances in metres."""
    if len(set(sites))<4:
        raise ValueError('Too few distinct landmark sites')
    occupied=[]
    rows=[]
    def choose(kind,candidates,first=False):
        if not candidates:
            raise ValueError('No legal site for '+kind)
        pick=candidates[0] if first else candidates[stream.draw(len(candidates))]
        occupied.append(pick)
        rows.append(dict(kind=kind,candidates=candidates,site=pick,cell=sites[pick]))
        return sites[pick]
    pool=range(len(sites))
    camp=choose('camp',[min(pool,key=lambda j:(d2(sites[j],0),j))],True)
    boss=choose('boss',[j for j in pool if j not in occupied and d2(sites[j],camp)>=BOSS_GAP**2])
    choose('treasure',[j for j in pool if j not in occupied and d2(sites[j],boss)>=TREASURE_GAP**2])
    choose('travel',[j for j in pool if j not in occupied])
    return rows


def tree(nodes,weighted):
    """Kruskal tree. Tie order is length key, lower node, then higher node."""
    root={j:j for j in nodes}
    def head(a):
        while a!=root[a]:
            a=root[a]
        return a
    out=[]
    for cost,a,b in sorted((w,min(i,j),max(i,j)) for w,i,j in weighted):
        if a not in root or b not in root:
            raise ValueError('Unknown node')
        x,y=head(a),head(b)
        if x!=y:
            root[y]=x
            out.append([a,b])
    if not root or len(out)!=len(root)-1:
        raise ValueError('Cannot span disconnected nodes')
    return out


def plan(sites,owner):
    """Connect zones once each, then span the site and its gates inside each.

    Trees are the intended links. Overlapping walks on the resulting grid
    are legal. Their union is not required to remain a tree.
    """
    if not connected(sites,owner):
        raise ValueError('A zone does not form one connected patch')
    pairs=adjacency(owner)
    links=tree(range(len(sites)),[(d2(sites[i],sites[j]),i,j) for i,j in pairs])
    gates=[]
    terminals=[{c} for c in sites]
    edges=borders(owner)
    for i,j in links:
        choices=[]
        for a,b in edges:
            if owner[a]==j:
                a,b=b,a
            if owner[a]==i and owner[b]==j:
                choices.append((d2(sites[i],a)+d2(sites[j],b),a,b))
        _,a,b=min(choices)
        gates.append([a,b])
        terminals[i].add(a)
        terminals[j].add(b)
    regions=[]
    for group in terminals:
        ordered=sorted(group)
        paths=tree(ordered,[(d2(a,b),a,b) for a in ordered for b in ordered if a<b])
        regions.append(dict(nodes=ordered,links=paths))
    return dict(links=links,gates=gates,regions=regions)


def hills():
    """Height levels of a cone-like hill. One vertical level is 0.3 m."""
    return [max(0,5-(abs(i%W-10)+abs(i//W-7))) for i in range(COUNT)]


def price(path,levels):
    """A flat step costs 1, plus the higher level at the edge in either direction."""
    if not path or len(levels)!=COUNT:
        raise ValueError('Missing path or terrain')
    coord(path[0])
    total=0
    for a,b in zip(path,path[1:]):
        if b not in neighbours(a):
            raise ValueError('Not a cardinal step')
        total+=1+max(levels[a],levels[b])
    return total


def route(a,b,cells,levels,weighted=True):
    """Dijkstra within one region. Prefer fewer steps, then earlier cell ID."""
    coord(a)
    coord(b)
    allowed=set(cells)
    if (a not in allowed or b not in allowed or len(levels)!=COUNT or
            any(type(h)!=int or h<0 for h in levels)):
        raise ValueError('Invalid walk domain or cost surface')
    frontier=[(0,0,a)]
    dist={a:(0,0)}
    parent={a:None}
    while frontier:
        cost,steps,i=heappop(frontier)
        if dist[i]!=(cost,steps):
            continue
        if i==b:
            path=[i]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            path.reverse()
            return dict(path=path,steps=steps,cost=price(path,levels))
        for j in neighbours(i):
            if j not in allowed:
                continue
            extra=max(levels[i],levels[j]) if weighted else 0
            candidate=(cost+1+extra,steps+1)
            if j not in dist or candidate<dist[j]:
                dist[j]=candidate
                parent[j]=i
                heappush(frontier,(*candidate,j))
    raise ValueError('No connected route')


def roads(layout,owner,levels):
    segments=[]
    for i,area in enumerate(layout['regions']):
        cells={c for c,g in enumerate(owner) if g==i}
        for a,b in area['links']:
            segments.append(dict(zone=i,ends=[a,b],short=route(a,b,cells,levels,False),
                                 cheap=route(a,b,cells,levels)))
    return segments


def network(sites,layout,segments,levels):
    """Count unique traversed edges and check genuine road reachability."""
    edges={tuple(sorted(gate)) for gate in layout['gates']}
    for segment in segments:
        path=segment['cheap']['path']
        edges.update(tuple(sorted(pair)) for pair in zip(path,path[1:]))
    graph={}
    for a,b in edges:
        graph.setdefault(a,set()).add(b)
        graph.setdefault(b,set()).add(a)
    found={sites[0]}
    todo=[sites[0]]
    while todo:
        for b in graph.get(todo.pop(),()):
            if b not in found:
                todo.append(b)
                found.add(b)
    return dict(reached=[i for i,c in enumerate(sites) if c in found],
                edges=[list(pair) for pair in sorted(edges)],
                cost=sum(price([a,b],levels) for a,b in edges))


def build(seed=SEED):
    """Generate once for a renderer. Impossible layouts explicitly fail."""
    rng=Stream(seed)
    sites,attempts=scatter(rng)
    phase=[rng.draw(len(WAVE)),rng.draw(len(WAVE))]
    straight=partition(sites)
    warped=partition(sites,phase,HZ)
    owner=warped['owner']
    edges=adjacency(owner)
    zones=solve(N,edges,owner[SPRING])
    if not zones['solution']:
        raise ValueError('No valid biome assignment')
    places=markers(sites,rng)
    layout=plan(sites,owner)
    levels=hills()
    segments=roads(layout,owner,levels)
    net=network(sites,layout,segments,levels)
    if len(net['reached'])!=N:
        raise ValueError('Disconnected road network')
    detours=[i for i,s in enumerate(segments)
             if s['cheap']['steps']>s['short']['steps'] and s['cheap']['cost']<s['short']['cost']]
    focus=max(detours,key=lambda i:segments[i]['short']['cost']-segments[i]['cheap']['cost'],default=-1)
    return dict(version=VERSION,seed=seed_bytes(seed).hex(),width=W,height=H,
                sites=sites,attempts=attempts,phase=phase,straight=straight,warped=warped,
                changed=[i for i in range(COUNT) if straight['owner'][i]!=owner[i]],
                edges=edges,spring=SPRING,zones=zones,places=places,layout=layout,
                levels=levels,segments=segments,focus=focus,network=net)


def restore(data,version):
    """Eight big-endian bytes carry only the seed. The rule version is external."""
    if version!=VERSION or type(data)!=bytes or len(data)!=8:
        raise ValueError('Expected eight bytes and the current generation rules')
    return build(int.from_bytes(data,'big'))


def timeline(world=None):
    """Return inclusive source tick intervals. Rendering need not use wall time."""
    w=build() if world is None else world
    f=w['focus']
    walks=w['segments'][f] if f>=0 else None
    durations=[
        ('scatter',30*len(w['attempts'])),('nearest',90),('bend',90),
        ('biomes',30*len(w['zones']['events'])),('camp',45),('bossCandidates',60),
        ('boss',45),('treasure',45),('travel',45),
        ('crossings',24*len(w['layout']['gates'])),('trees',15*len(w['segments']))]
    if walks is not None:
        durations+=[(kind,6*walks[kind]['steps']+30) for kind in ('short','cheap')]
    durations+=[('roads',12*len(w['segments'])+30),('replay',60)]
    start=0
    spans=[]
    for name,duration in durations:
        spans.append(dict(name=name,first=start,last=start+duration-1))
        start+=duration
    return spans


def frame(tick,world=None):
    """Pure post-event snapshot. Treat shared arrays as read-only.

    Static geometry and height levels live on build(). For a rendering loop
    pass that same world here. The two highlighted itineraries accumulate
    actual travel cost using the same terrain, even for the uniform search.
    """
    w=build() if world is None else world
    spans=timeline(w)
    if type(tick)!=int or not 0<=tick<=spans[-1]['last']:
        raise ValueError('Outside the demonstration')
    span=next(s for s in spans if tick<=s['last'])
    stage=span['name']
    t=tick-span['first']
    def reached(name):
        return tick>=next(s['first'] for s in spans if s['name']==name)
    pts=w['sites']
    attempt=None
    if stage=='scatter':
        attempt=w['attempts'][t//30]
        done=t//30+int(t%30>=15)
        pts=pts[:sum(a['accepted'] for a in w['attempts'][:done])]
    bend=min(HZ,max(0,t-15)) if stage=='bend' else HZ if reached('biomes') else 0
    if not reached('nearest'):
        board=dict(owner=[],borders=[],ties=[])
    elif stage=='nearest' and t<HZ:
        # Reveal the first arrival of equal-speed waves. A grey cell (-1)
        # has not been reached. Unreached edges are not political borders.
        full=w['straight']
        distances=[d2(c,pts[j]) for c,j in enumerate(full['owner'])]
        limit=max(distances)*t*t
        shown=[g if d*HZ*HZ<=limit else -1 for d,g in zip(distances,full['owner'])]
        board=dict(owner=shown,ties=[e for e in full['ties'] if shown[e[0]]>=0],
                   borders=[[a,b] for a,b in full['borders'] if min(shown[a],shown[b])>=0])
    elif bend==0:
        board=w['straight']
    elif bend==HZ:
        board=w['warped']
    else:
        board=partition(pts,w['phase'],bend)
    event=None
    zones=[None]*len(w['sites'])
    if stage=='biomes':
        event=w['zones']['events'][t//30]
        zones=event['zones']
    elif reached('camp'):
        zones=w['zones']['solution']
    places=[p for p in w['places'] if reached(p['kind'])]
    candidates=w['places'][1]['candidates'] if stage=='bossCandidates' else []
    layout=w['layout']
    cross=t//24+1 if stage=='crossings' else len(layout['gates']) if reached('trees') else 0
    segments=w['segments']
    local=t//15+1 if stage=='trees' else len(segments) if reached('trees') else 0
    preview=None
    if stage in ('short','cheap'):
        route_data=segments[w['focus']][stage]
        path=route_data['path'][:1+max(0,t-10)//6]
        preview=dict(path=path,steps=len(path)-1,cost=price(path,w['levels']))
    built=min(len(segments),1+t//12) if stage=='roads' else len(segments) if stage=='replay' else 0
    return dict(tick=tick,stage=stage,local=t,seed=w['seed'],sites=pts,attempt=attempt,
                resolved=attempt is not None and t%30>=15,
                bend=bend,owner=board['owner'],ties=board['ties'],borders=board['borders'],
                event=event,zones=zones,places=places,bossCandidates=candidates,
                links=layout['links'][:cross],gates=layout['gates'][:cross],
                trees=[s['ends'] for s in segments[:local]],preview=preview,
                roads=[s['cheap']['path'] for s in segments[:built]])


def report():
    """Small default-scene readings. Large draw arrays are available from build()."""
    w=build()
    straight,warped=w['straight'],w['warped']
    events=w['zones']['events']
    walk=w['segments'][w['focus']]
    c=walk['ends'][0]
    a,b=straight['owner'][c],warped['owner'][c]
    tie=next(t for t in range(HZ+1) if len(nearest(w['sites'],c,w['phase'],t)[1])>1)
    return dict(version=VERSION,seed=SEED,seedHex=w['seed'],seedBytes=len(seed_bytes(SEED)),
                reproduced=restore(seed_bytes(SEED),VERSION)==w,
                hz=HZ,lastTick=timeline(w)[-1]['last'],size=[W,H],minGap=MIN_GAP,
                sites=[coord(j) for j in w['sites']],attempts=len(w['attempts']),
                rejectedSquared=[r['distance2'] for r in w['attempts'] if not r['accepted']],
                straightTie=straight['ties'][0],tieWinner=straight['owner'][straight['ties'][0][0]],
                shifted=len(w['changed']),borderEdges=[len(straight['borders']),len(warped['borders'])],
                sample=dict(cell=c,point=coord(c),query=[v/SCALE for v in query(c,w['phase'])],
                            before=a,tieBend=tie,after=b),neighbours=w['edges'],
                spring=dict(point=coord(SPRING),zone=warped['owner'][SPRING]),
                forced=['marsh'],blocked=[e['zone'] for e in events if e['action']=='blocked'],
                undone=[e['zone'] for e in events if e['action']=='undo'],biomes=w['zones']['solution'],
                bossGap=BOSS_GAP,treasureFromBoss=TREASURE_GAP,places=w['places'],
                zoneTree=w['layout']['links'],localLinks=len(w['segments']),
                comparison=dict(zone=walk['zone'],ends=[coord(j) for j in walk['ends']],
                                steps=[walk[k]['steps'] for k in ('short','cheap')],
                                costs=[walk[k]['cost'] for k in ('short','cheap')]),
                reached=len(w['network']['reached']),uniqueRoadEdges=len(w['network']['edges']),
                networkCost=w['network']['cost'],
                rules=['IDs begin at zero. The earliest accepted centre wins a distance tie.',
                       'Only shared sides are neighbours. Adjacent biomes must differ.',
                       'Camp nearest southwest. Enumerate all legal sites before choosing the boss.',
                       'A step costs 1 plus the higher endpoint level. Each level is 0.3 m.',
                       'The trees choose endpoints. Least-cost walks solve each link separately.',
                       'Reproduction needs this generator and its fixed inputs. Some seeds fail.'],
                gameInternals=False,playerData=False)
