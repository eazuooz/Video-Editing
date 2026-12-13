"""Physical quantities and motion for the independent listening lab."""
from series import P,Q,sha,read
from acoustics034 import test,examples
import numpy as np

source=P/'trials/034-listening-slots.json'
assert sha(source)=='a1992e9e62c7020487acbe391dc9e47c99434794ff43e325fe654dc0af9cab79'
evidence=read(source)
slots={int(k):s for k,s in evidence['slots'].items()}
base=Q/'034'/evidence['path']
names=['idle','near','quiet','distant','coming','still','going','hard','soft','open','screen']
views={i:n for n,ids in enumerate((range(3,10),range(11,18),range(20,28),range(28,32)),1) for i in ids}
def pose(i,t,sound='idle'):
    assert (-1 if sound not in ("idle","coming","still","going") else 0)<=t<=1 and (i in views or (i==33 and sound in ('hard','open')))
    return dict(id=i,view=3 if i==33 else views[i],t=round(t,6),tone=names.index(sound))

def samples():
    speech=[pose(i,j/4)for i in views for j in range(5)]
    demos=[pose(i,j/4,r['asset'])for i,k in slots.items()for r in k['items']for j in range(5)]
    return speech+demos+[pose(i,-1,r["asset"]) for i,k in slots.items() if i!=12 for r in k["items"]]

def example(i,tick):
    s=slots[i]
    assert 0<=tick<s['lengthFrames']
    current=s['items'][0]
    for a,b in zip(s['items'],s['items'][1:]):
        if tick>=(a['stopFrame']+b['firstFrame'])//2:current=b
    start=current['firstFrame']
    pos=min(1,max(0,(tick-start)/(current['stopFrame']-start-1)))
    if i!=12 and tick<start:pos=max(-1,(tick-start)/9)
    return current,pose(i,pos,current['asset'])

def audio(i):
    s=slots[i];f=base/s['name']
    assert sha(f)==s['pcm']
    return np.fromfile(f,dtype='<f4')

def expected(row):
    tone=row['tone'];i=row['id']
    if not tone:
        tone=(1 if i<=5 else 2 if i<=7 else 3) if i<=9 else (
            5 if i==11 else 4 if i in (12,14,15) else 6 if i<=17 else
            7 if i<=26 else 8 if i==27 else 9 if i==28 else 10)
    return tone, int(tone in (7,8,10))

def verify():
    assert sha(P/'listening034.py')==evidence['driver']
    assert sha(P/'trials/034-acoustics.json')==evidence['basis']
    a=read(P/'trials/034-acoustics.json')
    assert sha(P/'acoustics034.py')==a['driver']
    assert test()==a['measurements']
    original=examples()
    for i,k in slots.items():
        raw=audio(i);assert len(raw)==800*k['lengthFrames']
        for r in k['items']:
            m,n=r['start'],r['end']
            assert m==r['firstFrame']*800 and n==r['stopFrame']*800
            assert np.array_equal(raw[m:n],original[r['asset']].astype('<f4'))
            for pos in (r['firstFrame'],r['stopFrame']-1):
                assert example(i,pos)[0]==r
        assert not np.any(raw[:14400]) and not np.any(raw[-14400:])
    assert sum(x['lengthFrames'] for x in slots.values())==1029
    return dict(frames=len(samples()),checks=a['measurements'])
