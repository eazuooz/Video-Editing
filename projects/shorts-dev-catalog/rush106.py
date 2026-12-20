"""106. Keep the three silent game excerpts on their original packet clocks.

A render is scoped to an accepted recording. Layout and source validation are
read-only and do not create a timing file or modify the script.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

import cue106 as cue
import film106
import gameview106 as guides
import flight106 as flight
import run_remaining as queue
import select106 as select
import survey106 as survey
from series import O, P, Q, W, disk, read, reserve, sha, store

PLAN=P/'plans/106.json'
ROOT=Q/'106'
GATE=film106.GATE
METHOD=P/'rush106.py'
TOTAL=sum(flight.TOTALS.values())
INPUT=P/'trials/106-voice-source-v1.json'


def layout(plan,job,limits):
    if (plan['n']!=106 or plan['status']!='locked' or len(plan['lines'])!=62
            or job['shortages'] or job['gameFrames']!=TOTAL or job['uniqueGameFrames']!=TOTAL
            or set(plan['gameShots'])!=set(flight.GAMES)):
        raise ValueError('Expected complete 106 timeline')
    flight.validate(job['cues'])
    for name,take in plan['gameShots'].items():
        if plan['clip']!=take['clip']:
            raise ValueError('Wrong recording')
        flight.timeline_clips(name,take,limits)
    offset=0
    rows=[]
    for i,(line,c) in enumerate(zip(plan['lines'],job['cues'],strict=True),1):
        name=c['shot']
        if (i!=c['id'] or i!=line['id'] or name!=line['shot'] or offset!=c['start']
                or type(c['count'])!=int or c['count']<=0):
            raise ValueError((i,'Invalid cue boundaries'))
        if name in flight.GAMES:
            for j,t in enumerate(c['sourcePts']):
                frame=offset+j
                rows.append(dict(shot=name,id=i,frame=frame,sourcePts=t,
                                 sourceIndex=c['sourceOffset']+j,file=f'{frame:06}.jpg'))
        elif name!=f'D{cue.score106.VIEWS[i]}':
            raise ValueError((i,'Unexpected experiment'))
        offset+=c['count']
    if (offset!=job['frames'] or offset!=job['engineFrames']+TOTAL
            or len(rows)!=TOTAL or len({r['sourcePts'] for r in rows})!=TOTAL):
        raise ValueError('Lost or duplicated ARC image')
    return rows


def original():
    if not __debug__ or sha(INPUT)!='58e9b1974b88a591cbc96f1c354e01a9163f8e71079d6821232704fc1e1e014a':
        raise ValueError('Review 106 sources')
    assert sha(flight.STUDY)==flight.STUDY_SHA and sha(flight.LOG)==flight.LOG_SHA
    study,limits=read(flight.STUDY),read(flight.LOG)
    assert survey.source()==study['source']==limits['source']
    assert study['clip']==survey.CLIP and study['localReviewOnly']
    assert sha(survey.EVIDENCE)==study['evidence'] and not study['publicUseConfirmed']
    assert sha(P/'select106.py')==limits['method']
    assert all(sha(P/k)==v for k,v in read(INPUT)['programs'].items())
    assert len(flight.packets())==3
    select.verify(flight.LOG.parent,{},select.prepare())
    assert guides.evidence()['source']==study['source']
    return study,limits


def locations():
    inputs=(GATE,METHOD,P/'guide106.py',guides.guide.FONT,P/'gameview106.py',P/'flight106.py',P/'survey106.py',P/'rush100.py')
    key=sha256(''.join(sha(f) for f in inputs).encode()).hexdigest()[:16]
    name='rush106-'+key
    return W/name,ROOT/(name+'.json')


def prepare():
    study,limits=original()
    gate_sha=sha(GATE)
    gate,plan=read(GATE),read(PLAN)
    h=sha(PLAN)
    import revised106
    assert read(INPUT)['plan']==revised106.pickup.PLAN
    assert h==revised106.revised_plan()==read(P/'trials/106.json')['lockedPlan']
    current,poses=cue.packets()
    path=ROOT/gate['timingPath']
    assert path.resolve()==path and path.parent==ROOT and sha(path)==gate['timing']
    job=read(path)
    assert all(job[k]==v for k,v in current.items())
    assert job['plan']==h and job['voice']==sha(cue.proofpath(106,h))
    assert job['clock']==sha(P/'cue100.py') and job['implementation']==sha(P/'cue106.py')
    assert job['guide']==sha(P/'guide106.py') and job['flight']==sha(P/'flight106.py')
    assert job['study']==flight.STUDY_SHA and job['fullFrameLog']==flight.LOG_SHA
    assert sha(W/job['score'])==job['scoreSha']
    film106.check_gate(gate,job,path,sha(path),read(cue.proofpath(106,h))['samples'])
    film106.check_clock(job,poses)
    rows=layout(plan,job,limits)
    root,receipt=locations()
    decision=dict(crops={k:[s['viewport']] for k,s in limits['shots'].items()},
                  source=plan['clip'],sourceSha=study['source'],originalAudio=False,
                  scale='1/1000',speed=1,outputRate='60/1',clockCheck=flight.report(),
                  placement='One frame per packet. Preserve the repeated G1 crop at 80. No cut reset within G3.',
                  study=flight.STUDY_SHA,fullFrameLog=flight.LOG_SHA,timelineSource=job['implementation'],
                  clock=job['clock'],detailSource=job['flight'],markers=sha(P/'gameview106.py'),
                  markerEvidence=guides.evidence())
    assert gate_sha==sha(GATE)
    meta=dict(plan=h,timing=gate['timing'],voice=job['voice'],voiceGate=gate_sha,
              impl=sha(METHOD),decision=decision,base=root.as_posix(),publicApproved=False,realtimePlayback=False)
    return root,receipt,meta,rows,limits


def pictures(limits):
    import av
    with av.open(str(survey.SOURCE)) as media:
        video=survey.stream(media)
        video.thread_count=2
        for name in flight.GAMES:
            shot=limits['shots'][name]
            media.seek(max(0,shot['before'][0]-flight.SCALE),stream=video,backward=True)
            frames=select.checked_frames(media.decode(video),shot)
            for j,frame in enumerate(frames):
                assert frame.pts==shot['pts'][j]
                image=guides.panel(frame.to_image(),name,shot,j)
                assert image.size==(984,984) and image.mode=='RGB'
                yield name,j,frame.pts,image,guides.active(name,shot,j)


def verify(root,receipt,meta,rows):
    doc=read(receipt)
    assert all(doc[k]==v for k,v in meta.items())
    assert root.resolve()==root and root.parent==W and sha(receipt.with_suffix('.jpg'))==doc['sheetSha']
    shots=read(flight.LOG)['shots']
    assert len(doc['frames'])==len(rows)==len(list(root.glob('*.jpg')))==TOTAL
    for row,out in zip(rows,doc['frames'],strict=True):
        assert all(out[k]==v for k,v in row.items())
        f=root/row['file']
        assert f.resolve()==f and sha(f)==out['sha256']
        name,j=row['shot'],row['sourceIndex']
        assert out['marked']==guides.active(name,shots[name],j)
    assert doc['previews']==[r for r in doc['frames'] if r['preview']]
    print(receipt,sha(receipt),TOTAL,len(doc['previews']),flush=True)


def render():
    from PIL import ImageChops, ImageStat
    from rush100 import sheet
    with reserve('rush106'):
        disk()
        assert 106 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(106)
        assert not (P/'delivery/106.json').exists() and not (O/'106').exists()
        root,receipt,meta,rows,limits=prepare()
        if root.exists() or receipt.exists() or receipt.with_suffix('.jpg').exists():
            raise FileExistsError('Inspect existing 106 panels')
        assert root.resolve()==root and root.parent==W
        root.mkdir()
        trace=[]
        previous=None
        for row,(name,j,t,image,on) in zip(rows,pictures(limits),strict=True):
            assert (name,j,t)==(row['shot'],row['sourceIndex'],row['sourcePts'])
            out=BytesIO()
            image.save(out,format='JPEG',quality=97,subsampling=0)
            raw=out.getvalue()
            with (root/row['file']).open('xb') as stream:
                stream.write(raw)
            gray=image.crop((60,60,924,924)).convert('L').resize((96,96))
            diff=None if not j else round(ImageStat.Stat(ImageChops.difference(previous,gray)).mean[0],3)
            previous=gray
            edge=(not j or j==flight.TOTALS[name]-1 or j in limits['shots'][name]['detailIndices']
                  or trace[-1]['marked']!=on or trace[-1]['id']!=row['id'] or (diff or 0)>25)
            if j and (trace[-1]['marked']!=on or trace[-1]['id']!=row['id']):
                trace[-1]['preview']=True
            trace.append(dict(row,marked=on,sha256=sha256(raw).hexdigest(),change=diff,preview=edge))
        assert len(trace)==TOTAL
        previews=[row for row in trace if row['preview']]
        digest=sheet(root,receipt.with_suffix('.jpg'),previews)
        assert prepare()==(root,receipt,meta,rows,limits)
        store(receipt,dict(meta,frames=trace,previews=previews,sheetSha=digest))
        verify(root,receipt,meta,rows)


if __name__=='__main__':
    if sys.argv[1:]==['--render']:
        render()
    elif not sys.argv[1:]:
        original()
        print('Checked ARC source and packet clock',flight.report())
        if GATE.is_file():
            folder,record,info,frames,_=prepare()
            if record.exists():
                verify(folder,record,info,frames)
    else:
        raise SystemExit('Omit arguments to verify, or --render for accepted 106')
