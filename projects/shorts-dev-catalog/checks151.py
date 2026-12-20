"""Read the white window, button seam, mallet positions and signed ruler from GPU masks."""
from math import isclose
import score151 as score


def expected(row):
    states=score.expected(row)
    for s in states:
        assert s['second']-s['first']==12000 and s['strike']-s['command']==1200
        assert (s['travel']==1200)==bool(s['contact'])
        assert s['visible']==int(s['lamp'] and not s['hidden'])
    return states


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i
    assert report_model==score.model.report() and trace['state']==expected(row)
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,90]
    assert trace['sample']==400*row['clock']
    assert isclose(trace['seconds'],trace['sample']/24000,abs_tol=1.e-5)
    pix,safe=trace['pixels'],trace['safe']
    assert len(pix)==len(safe)==32 and sum(pix)==1080**2 and sum(safe)==1024*780
    assert all(0<=a<=b for a,b in zip(safe,pix))
    assert not pix[15] and not pix[30] and not pix[31]
    flags=[]
    gaps=[]
    for lane,s in enumerate(trace['state']):
        x=286+508*lane
        base=1+15*lane
        def visible(offset,n,exact=False):
            k=base+offset
            if safe[k]!=pix[k] or pix[k]<n or ((exact or not n) and pix[k]!=n):
                flags.append([i,'Coverage',k,safe[k],pix[k],n])
            if pix[k] and not (x-236<=trace['left'][k]<=trace['right'][k]<x+236 and
                               150<=trace['top'][k]<=trace['bottom'][k]<930):
                flags.append([i,'Outside lane',k])
        def rectangle(offset,left,top,w,h):
            k=base+offset
            actual=[trace[a][k] for a in ('left','top','right','bottom')]
            if actual!=[left,top,left+w-1,top+h-1]:
                flags.append([i,'Bounds',k,actual])
        visible(0,4900 if not (s['hidden'] or s['lamp']) else 0)
        visible(1,4900*s['visible'])
        visible(2,120*130*s['hidden'],True)
        if s['hidden']:
            rectangle(2,x+82,192,120,130)
        light=0x93adbd if s['hidden'] else 0xfffae7 if s['visible'] else 0x40576e
        if trace['lights'][lane]!=light:
            flags.append([i,'Lamp RGB',lane])
        for j,beat in enumerate((s['first'],s['second'])):
            visible(3+j,5400)
            visible(5+j,970)
            y=226+max(0,36-12*abs(row['clock']-beat//400))
            if trace['top'][base+3+j]!=263 or trace['bottom'][base+5+j]!=y:
                flags.append([i,'Wooden cue alignment',lane,j])
        visible(7,2400)
        visible(8,132*38,True)
        visible(9,138*38,True)
        end=537+108*s['travel']//1200
        rectangle(8,x-66,end-38,132,38)
        rectangle(9,x-69,645,138,38)
        gap=trace['top'][base+9]-1-trace['bottom'][base+8]
        gaps.append(gap)
        if gap!=645-end or (gap==0)!=bool(s['contact']):
            flags.append([i,'Physical gap',lane,gap])
        if trace['tips'][lane]!=(base+8 if s['contact'] else 0) or trace['pads'][lane]!=base+9:
            flags.append([i,'Contact seam',lane])
        visible(10,2250*s['pressed'])
        visible(11,680*s['pressed'])
        visible(12,8*82,True)
        rectangle(12,x-4,752,8,82)
        if s['pressed']:
            marker=x+15*s['error']//400
            if (trace['left'][base+11],trace['right'][base+11])!=(marker-17,marker+16):
                flags.append([i,'Error scale',lane])
        visible(13,3200)
    return dict(frame=i,id=row['id'],clock=row['clock'],view=row['view'],tick=row['tick'],
                sample=trace['sample'],state=trace['state'],gap=gaps,visible=safe[1:30],
                lamps=trace['lights']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Camera orientation changed')
    for cue in (4,5,10,14,16,17,23,26,28,31,32,35,40,41,46,47,49,50,55,56):
        a,b=(hashes[f'{ids[cue,t]:05}.png'] for t in (0,60))
        if a==b:
            flags.append([cue,'No visible change'])
    def result(cue):
        tr=trace[ids[cue,60]]
        assert all(s['pressed'] for s in tr['state'])
        return [s['error'] for s in tr['state']]
    deltas=[result(cue) for cue in (5,32,41,50,56)]
    assert deltas==[[1200,0],[3600,0],[-1200,1200],[0,2400],[1200,0]]
    for view in score.LISTEN:
        records={r['pose']['clock']:r for r in trace if r['pose']['view']==view}
        schedule=score.mix_plan(view)
        for event in schedule['events']:
            frame=event['sample']//400
            tr=records[frame]
            assert tr['sample']==event['sample']
            if event['kind']=='key' and not tr['state'][schedule['lane']]['contact']:
                flags.append([view,'Key not at event boundary'])
    return dict(errorSamples=deltas,soundPlans=[score.mix_plan(v) for v in score.LISTEN],
                originalAudioUsed=False,pilotHasAudio=False)
