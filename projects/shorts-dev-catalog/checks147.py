"""Inspect the actual lamp pixels, projected tool and target without caption overlays."""
from base64 import b64decode
from math import isclose
import score147 as score


def expected(row):
    return score.expected(row)


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['firstHitAt60']==75
    assert trace['state']==expected(row)
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,55]
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1e-5)
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=a<=b for a,b in zip(inside,pix))
    lamps=b64decode(trace['lamps'],validate=True)
    assert len(lamps)==50
    flags=[]
    for j,s in enumerate(trace['state']):
        tag=2+8*j
        expected_read=bytes([tag+2]*s['ticks']+[tag+3]*(25-s['ticks']))
        if lamps[j*25:j*25+25]!=expected_read:
            flags.append([i,'Incorrect budget display',j])
        for offset,minimum in enumerate([3600,310,600*s['ticks'],600*(25-s['ticks']),3200,800,4900,110]):
            k=tag+offset
            if inside[k]!=pix[k] or inside[k]<minimum or (not minimum and pix[k]):
                flags.append([i,'Coverage',k,inside[k],pix[k],minimum])
        start=540-242+s['cell']*180+s['tenths']*18
        edge=start+57+s['reach']*34+12
        glow=18+j
        if (inside[glow] < 1600 if s['hit'] else pix[glow]!=0) or inside[glow]!=pix[glow]:
            flags.append([i,'Incorrect strike ring',j])
        gap=trace['left'][tag+6]-trace['right'][tag+5]-1
        if abs(gap-(863-edge))>2 or (s['hit'] and gap!=0):
            flags.append([i,'Face to head gap',j,gap])
        if abs(trace['right'][tag+5]+1-edge)>2 or abs(trace['left'][tag]-72)>18:
            flags.append([i,'Measure strike/starting box',j])
    rows=[[k for k in (*range(tag,tag+8),18+j) if pix[k]>0] for j,tag in enumerate((2,10))]
    for k in rows[0]+rows[1]:
        if not (28<=trace['left'][k]<=trace['right'][k]<1052
                and 150<=trace['top'][k]<=trace['bottom'][k]<930):
            flags.append([i,'Bounds',k])
    if max(trace['bottom'][k] for k in rows[0])>=min(trace['top'][k] for k in rows[1]):
        flags.append([i,'Rows overlap'])
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],state=trace['state'],
                visible=inside[2:20],hammerEdges=[trace['right'][k] for k in (7,15)]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def hit(i,t):
        return [s['hit'] for s in trace[ids[i,t]]['state']]
    assert hit(41,60)==[0,1] and hit(43,60)==[0,1] and hit(44,60)==[1,1]
    assert hit(49,60)==[0,1] and hit(50,60)==[1,1]
    for i in (4,6,20,24,30,37,40,46,49,50,52):
        if hashes[f'{ids[i,0]:05}.png']==hashes[f'{ids[i,60]:05}.png']:
            flags.append([i,'Unchanged clock or tool'])
    head=[trace[ids[cue,60]]['top'][15] for cue in (21,22)]
    if head[0]-head[1]<15:
        flags.append('Hammer lift hidden')
    return dict(impactFrame=75,firstDualDisplay=76,manualFrame=180)
