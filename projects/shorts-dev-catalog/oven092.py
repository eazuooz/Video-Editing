"""Bake the small 60 Hz grid once. Both Unity cameras read the very same field."""
from series import P, Q, sha, store, read, reserve
from flame092 import Plume, Prop, x, y, z, np, SHAPE
from pathlib import Path
import hashlib

PIN=sha(P/'flame092.py')
ROOT=Q/'092'/('heat-'+sha(Path(__file__))[:16]+'-'+PIN[:8])
REPORT=ROOT/'cells.json'
RAW=ROOT/'cells.bin'
COUNT=int(np.prod(SHAPE))*4


def motions():
    # The picture loop is sampled from the control, before the ball is introduced.
    for name,start,last in [('rise',0,115),('idle',72,210),('cross',72,182),('gust',72,188),
                            ('pot',0,132),('steak',0,132)]:
        p=Plume()
        for k in range(last+1):
            frame=k-start
            if name=='cross' and frame>=12:
                prop=Prop('ball',21-(frame-12)*.70,14,-.70)
            elif name in ('pot','steak'):
                prop=Prop(name,0,17)
            else:
                prop=Prop()
            rise=(name!='rise' or k>=18)
            curl=(name!='rise' or k>=66)
            wind=.138*min(1,(frame-22)/12) if name=='gust' and 22<frame<80 else 0.
            p.step(prop,rise,curl,wind)
            if frame>=0:yield name,frame,p,prop


def describe(p,prop):
    vector=p.centre_velocity()
    pack=np.stack((p.heat,p.smoke,p.fuel,p.emission()),axis=3)
    assert np.isfinite(pack).all() and np.isfinite(vector).all()
    assert not pack[prop.cells()].any()
    def value(a):
        return round(float(a),5)
    # Thin front slice of the box, sampled on a regular grid for flow arrows.
    blocked=prop.cells()
    arrows=[]
    for j in range(2,36,4):
        for i in range(3,34,4):
            slot=8,j,i
            if p.heat[slot]<.15 or blocked[slot]:continue
            arrows.extend([i-17.5,j+.5,value(vector[2][slot]),value(vector[1][slot])])
    points=[]
    for j in range(0,34,3):
        for i in range(2,35,3):
            lum=pack[:,j,i,3].sum()
            if lum>.28:points.extend([i-17.5,j+.5,value(lum)])
    q=(8,2,17)
    sample=[p.heat[q],p.fuel[q],vector[2][q],vector[1][q],p.smoke[q]]
    light=p.lamp()
    assert light[3]>0
    sheet=np.clip(pack*255+.5,0,255).astype('uint8').tobytes()
    assert len(sheet)==COUNT
    rec=dict(lamp=list(map(value,light)),sample=list(map(value,sample)),arrows=arrows,points=points,
             shape=prop.name,cx=value(prop.cx),cy=prop.cy,
             maxFlow=value(np.max(np.abs(vector))),div=list(map(value,p.div)))
    return rec,sheet


def open_report():
    meta=read(REPORT)
    assert meta['method']==sha(Path(__file__)) and meta['model']==PIN and sha(RAW)==meta['file']
    assert meta['stride']==COUNT and RAW.stat().st_size==COUNT*meta['total']
    return meta


def build():
    if REPORT.exists():
        return open_report()
    assert not ROOT.exists()
    with reserve('grid-092'):
        ROOT.mkdir()
        takes={}
        count=0
        with RAW.open('xb')as stream:
            for key,k,p,prop in motions():
                rec,sheet=describe(p,prop)
                rows=takes.setdefault(key,[])
                assert len(rows)==k
                rows.append(dict(frame=count,sha=hashlib.sha256(sheet).hexdigest(),**rec))
                stream.write(sheet)
                count+=1
        assert count==116+139+111+117+133+133
        assert takes['idle'][10]['sha']==takes['cross'][10]['sha']==takes['gust'][10]['sha']
        assert takes['idle'][42]['sha']!=takes['cross'][42]['sha']
        store(REPORT,dict(method=sha(Path(__file__)),model=PIN,file=sha(RAW),total=count,stride=COUNT,
                          axes='zyx',values=['heat','smoke','fuel','emission'],fps=60,takes=takes))
    return open_report()


if __name__=='__main__':
    m=build()
    print(REPORT,sha(REPORT),m['file'],m['total'])
    for name,t in m['takes'].items():
        print(name,len(t),[(round(min(c),2),round(max(c),2)) for c in zip(*(r['lamp']for r in t))])
