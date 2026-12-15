"""Separate the four cost blocks horizontally before lowering them. Only cue 22 changes."""
from pilot073 import capture, validate, root, W, P, sha, read, store
from grid073 import panel,grid as original_grid,trace
from score073 import pose as initial, ease, TICKS
from functools import lru_cache
from pathlib import Path
import sys

receipt=root/'staggered-22.json'
def pose(i,tick):
    row=initial(i,tick)
    if i!=22:return row
    assert row['view']==5 and row['stats']==[4,6,3,5] and TICKS[i]==60
    props=row['things']
    for j in range(4):
        at=(j+1)*9
        props[at]=(j-1.5)*1.49*ease(min(1,tick/31))
        height=sum(row['stats'][:j])*.164
        props[at+1]=-1.61+height*(1-ease(max(0,(tick-31)/29)))
    # Adjacent boxes may touch along an edge but must never share face area.
    for k in range(9,len(props)-9,9):
        assert props[k+9]-props[k]>=props[k+3] or props[k+10]-props[k+1]>=props[k+4]-1.e-7
    return row

def shoot():
    assert sys.argv[1:]==['shoot'] and not receipt.exists()
    rows=[pose(22,j) for j in range(61)]
    for j in (0,60):
        assert all(abs(a-b)<1.e-7 for a,b in zip(rows[j]['things'],initial(22,j)['things'],strict=True))
    folder,cfg=capture('full',rows)
    data=validate(folder,cfg,rows)
    store(receipt,dict(driver=sha(Path(__file__)),before=sha(root/'edition-e44a7d69963824c0/encoded.json'),
      cause='Coplanar moving rectangles at frame 2602',revision='22 only, separate before lowering',new=data))

@lru_cache(None)
def path():
    audit=read(receipt)
    assert audit['driver']==sha(Path(__file__))
    data=audit['new']
    folder=W/data['folder']
    assert sha(folder/'trace.csv')==data['trace'] and len(data['frames'])==61
    assert all(sha(folder/f'{j:05}.png')==v for j,v in enumerate(data['frames']))
    return folder.as_posix()

def grid(c,v,engine):
    if c['id']!=22:return original_grid(c,v,engine)
    old=c['views'][v][2]
    tick=old-887
    assert int(trace(engine['folder'])[old][0]['tick'])==tick
    return panel(path(),tick,pose(22,tick))

def measured_row(i,idx,original):
    if i!=22:return original
    new,=trace(path())[idx-887]
    assert new['id']==original['id']=='22' and new['tick']==original['tick']
    return new
if __name__=='__main__':shoot()
