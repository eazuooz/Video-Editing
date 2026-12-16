"""Two layouts with identical land area and count. Distances are between centres."""
from math import cos, sin, sqrt, pi, floor, dist, isfinite
from random import Random
from itertools import combinations
from dataclasses import dataclass


@dataclass(frozen=True)
class Site:
    size: float
    inner: float = 0.

    def __post_init__(self):
        if not (isfinite(self.size) and 0 <= self.inner < self.size/2):
            raise ValueError('Empty site')

    def contains(self, p):
        if not all(0 <= x < self.size for x in p):
            return False
        if not self.inner:
            return True
        return self.inner <= dist(p,(self.size/2,)*2) < self.size/2

    def draw(self,rng):
        if not self.inner:
            return (rng.random()*self.size,rng.random()*self.size)
        return around(rng,(self.size/2,)*2,self.inner,self.size/2)


def around(rng,origin,inner,outer):
    angle = rng.random()*2*pi
    radius = sqrt(rng.uniform(inner**2,outer**2))
    return origin[0]+radius*cos(angle),origin[1]+radius*sin(angle)


def plant(site,gap,seed,tries=30,limit=None):
    if not (isfinite(gap) and gap>0 and type(tries) is int and tries>0):
        raise ValueError('Bad spacing or number of tries')
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError('Invalid count')
    rng=Random(seed)
    unit=gap/sqrt(2)
    def cell(p):
        return floor(p[0]/unit),floor(p[1]/unit)
    points=[site.draw(rng)]
    active=[0]
    grid={cell(points[0]):0}
    events=[]
    while active and (limit is None or len(points)<limit):
        slot=rng.randrange(len(active))
        parent=active[slot]
        calls=[]
        added=None
        for _ in range(tries):
            p=around(rng,points[parent],gap,2*gap)
            x,y=cell(p)
            if not site.contains(p):
                calls.append((p,'outside',()))
                continue
            near=tuple(grid[(a,b)] for a in range(x-2,x+3) for b in range(y-2,y+3) if (a,b) in grid)
            if any(dist(p,points[j])<gap for j in near):
                calls.append((p,'close',near))
                continue
            added=len(points)
            assert (x,y) not in grid
            grid[x,y]=added
            points.append(p)
            active.append(added)
            calls.append((p,'accept',near))
            break
        if added is None:
            active[slot]=active[-1]
            active.pop()
        events.append(dict(parent=parent,added=added,active=len(active),calls=calls))
    return points,events


def scatter(site,count,seed):
    rng=Random(seed)
    return [site.draw(rng) for _ in range(count)]


def distances(points,gap):
    pairs=[(dist(a,b),i,j) for (i,a),(j,b) in combinations(enumerate(points),2)]
    return dict(conflicts=sum(d<gap for d,i,j in pairs),closest=list(min(pairs)))


def experiment():
    records=[]
    for site,limit in [(Site(9),None),(Site(24,9),100)]:
        points,events=plant(site,1,85,limit=limit)
        free=scatter(site,len(points),85)
        # Independently check every decision against all points present at the time.
        n=1
        parents={0}
        audit=0
        for e in events:
            assert e['parent'] in parents
            for p,result,near in e['calls']:
                audit+=1
                close=[j for j,a in enumerate(points[:n]) if dist(a,p)<1]
                reason='outside' if not site.contains(p) else 'close' if close else 'accept'
                assert result==reason
                if reason!='outside':
                    assert set(close)<=set(near)
            if e['added'] is None:
                assert len(e['calls'])==30
                parents.remove(e['parent'])
            else:
                assert e['added']==n and e['calls'][-1][0]==points[n]
                parents.add(n)
                n+=1
            assert e['active']==len(parents)
        assert n==len(points)
        records.append(dict(total=n,events=len(events),audited=audit,remaining=len(parents),
                            random=distances(free,1),spaced=distances(points,1)))
    return records
