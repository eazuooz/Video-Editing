"""Controlled obstructions on an upright column. Reuse the other three fields."""
import hashlib
from pathlib import Path
import oven092 as original
from oven092 import COUNT, Plume, Prop, describe, Q, PIN, sha, read, store, reserve, SHAPE
import numpy as np

ROOT=Q/'092'/('control-'+sha(Path(__file__))[:16])
REPORT=ROOT/'cells.json'
RAW=ROOT/'cells.bin'
PARENT='7f6c4ea8b30846d83ec8db419abc1fb7c805e3ff4bdfde25f3960ad794b91718'


def controlled(name):
    p=Plume()
    warm=72 if name in ('cross','upright') else 0
    for k in range(warm+111 if warm else 133):
        i=k-warm
        prop=Prop()
        if name=='cross' and i>=12:
            prop=Prop('ball',21-(i-12)*.70,14,-.70)
        if name in ('pot','steak'):
            prop=Prop(name,0,17)
        p.step(prop,curl=k%6==0)
        if i>=0:yield describe(p,prop)


def open_report():
    d=read(REPORT)
    assert d['parent']==sha(original.REPORT)==PARENT
    assert d['method']==sha(Path(__file__)) and d['model']==PIN and sha(RAW)==d['file']
    assert d['stride']==COUNT and RAW.stat().st_size==COUNT*d['total']
    return d


def build():
    if REPORT.exists():return open_report()
    assert sha(original.REPORT)==PARENT and not ROOT.exists()
    data=original.open_report()
    takes=data['takes']
    with reserve('grid-092-control'):
        ROOT.mkdir()
        with RAW.open('xb')as out,original.RAW.open('rb')as source:
            for key in ('rise','idle','gust'):
                for row in takes[key]:
                    source.seek(row['frame']*COUNT)
                    block=source.read(COUNT)
                    assert hashlib.sha256(block).hexdigest()==row['sha']
                    row['frame']=out.tell()//COUNT
                    out.write(block)
            for key in ('cross','upright','pot','steak'):
                takes[key]=[]
                for rec,block in controlled(key):
                    takes[key].append(dict(frame=out.tell()//COUNT,sha=hashlib.sha256(block).hexdigest(),**rec))
                    out.write(block)
        assert all(a['sha']==b['sha'] for a,b in zip(takes['upright'][:12],takes['cross'][:12],strict=True))
        assert RAW.stat().st_size==860*COUNT
        data.update(method=sha(Path(__file__)),parent=PARENT,total=860,file=sha(RAW),
                    controlledSwirlEvery=6,reused=['rise','idle','gust'])
        store(REPORT,data)
    return open_report()


if __name__=='__main__':
    doc=build()
    print(sha(REPORT),sha(RAW),doc['total'])
    raw=np.memmap(RAW,'uint8','r').reshape(-1,*SHAPE,4)
    for key in ['upright','cross']:
        print(key,[(k,int(raw[doc['takes'][key][k]['frame'],8,14,17,0])) for k in (10,22,32,42,50,55,66,75,87)])
