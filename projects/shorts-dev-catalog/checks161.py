"""Check each visible tag against an independently projected ray."""
from base64 import b64decode
from math import isclose
import score161 as score

expected=score.expected
TAGS={'floor':1,'near':2,'far':3,'reader':4,'silhouette':5,'mask':7}


def rays(state):
    x,y,_=state['reader']
    u,v=state['centre']
    r=state['radius']
    sign=-1 if state['case']=='fixed' else 1
    probes=[(x,y,True)]+[(u+sign*dx,v,False) for dx in (92,r-3,r+3,197)]
    return bytes(TAGS[score.model.probe(state,a,b,body)['result']] for a,b,body in probes)


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['rampPixels']==240
    state=expected(row)
    x,y,z=state['reader']
    u,v=state['centre']
    wanted=dict(x=x-540,y=540-y,z=z,cx=u-540,cy=540-v,radius=state['radius'],
                mode=score.model.CASES.index(state['case']))
    assert all(isclose(trace['state'][k],val,abs_tol=1e-4) for k,val in wanted.items())
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,0]
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1e-5)
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=a<=b for a,b in zip(inside,pix))
    ids=b64decode(trace['probe'],validate=True)
    flags=[]
    if ids!=rays(state):
        flags.append([i,'Ray mismatch',list(ids),list(rays(state))])
    for tag in (2,3,4,5,6,8,9):
        if not pix[tag]:
            continue
        if pix[tag]!=inside[tag] or not (28<=trace['left'][tag]<=trace['right'][tag]<1052 and
                150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Mask outside safe bounds',tag])
    mode=state['case']
    if mode=='mask':
        if pix[7]!=1080**2:
            flags.append([i,'Mask missing'])
    elif min(inside[8],inside[9])<3200 or inside[2]<340000 or pix[7]:
        flags.append([i,'Shelf or parcels cropped'])
    for tag in (4,5):
        if ids[0]==tag and inside[tag]<4800:
            flags.append([i,'Lost shopper',tag])
    if mode not in ('cut','fixed') and pix[3]:
        flags.append([i,'Unexpected blue books'])
    if mode in ('cut','fixed') and inside[3]<1200:
        flags.append([i,'Back shelf missing'])
    if mode=='silhouette' and pix[4] or mode!='silhouette' and pix[5]:
        flags.append([i,'Silhouette mode'])
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],
                probes=list(ids),case=mode,visible=inside[1:10]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def read(cue,tick=60):
        return trace[ids[cue,tick]]
    for cue,tag,offset in ((4,4,0),(5,2,0),(29,2,0),(32,4,0),(33,3,1),(34,1,1),
                           (38,3,1),(39,2,1),(49,5,0),(50,4,0)):
        if b64decode(read(cue)['probe'])[offset]!=tag:
            flags.append(['Visibility comparison',cue,offset])
    heights=[read(cue)['bottom'][4]-read(cue)['top'][4]+1 for cue in (23,20,26)]
    if not (115<=heights[0]<=121 and heights[1]==heights[2] and heights[1]>=195):
        flags.append(['Body visibility',heights])
    if read(26)['pixels'][3]<=read(20)['pixels'][3]:
        flags.append('Increasing radius did not reveal more books')
    for left,right in ((4,5),(33,34),(49,50)):
        if len({hashes[f'{ids[cue,60]:05}.png'] for cue in (left,right)})!=2:
            flags.append(['Window did not change',left,right])
    return dict(heights=heights,radii=[60,120,180],modes=list(score.model.CASES))
