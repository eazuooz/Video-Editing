"""Use lower props so more of the column reaches the sides before cooling."""
import hashlib
from pathlib import Path
from chamber092 import original, COUNT, Plume, Prop, describe, Q, PIN, sha, read, store, reserve, SHAPE, np
import chamber092 as first

ROOT=Q/'092'/('simmer-'+sha(Path(__file__))[:16])
REPORT=ROOT/'cells.json'
RAW=ROOT/'cells.bin'
PARENT='350ade592269c2da5e125276fbbdf15417756fdb93aecb3a5d826773c25f56bd'


def open_report():
    d=read(REPORT)
    assert d['previous']==sha(first.REPORT)==PARENT
    assert d['method']==sha(Path(__file__)) and d['model']==PIN and sha(RAW)==d['file']
    assert d['stride']==COUNT and RAW.stat().st_size==COUNT*d['total']
    return d


def build():
    if REPORT.exists():return open_report()
    assert sha(first.REPORT)==PARENT and not ROOT.exists()
    data=first.open_report()
    takes=data['takes']
    with reserve('grid-092-simmer'):
        ROOT.mkdir()
        with RAW.open('xb') as out,first.RAW.open('rb')as src:
            out.write(src.read(594*COUNT))
            for key in ('pot','steak'):
                takes[key]=[]
                p=Plume()
                prop=Prop(key,0,12)
                for k in range(133):
                    p.step(prop,curl=k%6==0)
                    rec,block=describe(p,prop)
                    takes[key].append(dict(frame=out.tell()//COUNT,sha=hashlib.sha256(block).hexdigest(),**rec))
                    out.write(block)
        assert RAW.stat().st_size==860*COUNT
        data.update(method=sha(Path(__file__)),previous=PARENT,file=sha(RAW),reused=['rise','idle','gust','upright','cross'])
        store(REPORT,data)
    return open_report()


if __name__=='__main__':
    doc=build()
    print(sha(REPORT),sha(RAW),doc['total'])
    raw=np.memmap(RAW,'uint8','r').reshape(-1,*SHAPE,4)
    for key in ('pot','steak'):
        for k in (28,35,42,56,68):
            m=raw[doc['takes'][key][k]['frame'],:,13:20,:,0]
            print(key,k,m[:,:,:12].max(),m[:,:,24:].max(),m[8,:,:12].max(),m[8,:,24:].max())
