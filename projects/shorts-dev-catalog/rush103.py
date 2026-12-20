"""Local 103 flight panels. The default invocation verifies only. --render requires reserve."""
import argparse
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path

import cue103 as cue
import film103
import flight103
import lock103 as lock
from production_scope import excluded
from select103 import checked_frames
from series import D, O, P, Q, W, read, reserve, sha, store

BASE = Q/'103'
GATE = film103.GATE
PLAN = P/'plans/103.json'
CONTACT = lock.LOG
STUDY = lock.STUDY
METHOD = Path(__file__).resolve()


def locations():
    sources = (GATE,METHOD,P/'flight103.py',P/'guide103.py',P/'guide100.py',P/'rush100.py')
    key = sha256(''.join(sha(p) for p in sources).encode())
    name = 'rush103-'+key.hexdigest()[:16]
    return W/name, BASE/(name+'.json')


def check_gate(gate, job, timing_sha, plan_sha, voice_sha):
    if (gate['n'] != 103 or gate['plan'] != plan_sha or job['plan'] != plan_sha
            or gate['voice'] != voice_sha or job['voice'] != voice_sha or gate['timing'] != timing_sha
            or gate['reviewed'] != list(range(1,56)) or gate['holds'] != []
            or gate['listened'] is not True or gate['acceptedRaw'] is not True
            or any(gate[k] != job[k] for k in ('audit','scoreSha'))):
        raise ValueError('Timing or accepted voice review changed')


def layout(plan, job, limits):
    """Address local 60 Hz cues inside complete 30 Hz windows, without resetting G3."""
    if (plan['n'] != 103 or plan['status'] != 'locked' or job['shortages']
            or len(plan['lines']) != 55 or set(limits['shots']) != set(cue.GAMES)
            or set(plan['gameShots']) != set(cue.GAMES)
            or (job['gameFrames'],job['uniqueGameFrames']) != (630,315)):
        raise ValueError('Expected three locked flight windows and a complete timeline')
    clocks, offsets = {}, dict.fromkeys(cue.GAMES,0)
    for key,take in plan['gameShots'].items():
        if take['clip'] != plan['clip']:
            raise ValueError('Unexpected recording')
        clocks[key] = cue.timeline_clips(key,take,limits)
    frame, rows = 0, []
    for i,(line,c) in enumerate(zip(plan['lines'],job['cues'],strict=True),1):
        shot, n = line['shot'], c['count']
        if (line['id'] != i or c['id'] != i or c['shot'] != shot or c['start'] != frame
                or type(n) is not int or n <= 0):
            raise ValueError((i,'wrong frame range or cue'))
        frame += n
        if shot not in clocks:
            if shot != f'D{cue.score103.VIEWS.get(i)}' or 'sourcePts' in c:
                raise ValueError((i,'wrong demonstration'))
            continue
        off = offsets[shot]
        if (i not in cue.INSERTS[shot] or c['sourceOffset'] != off or n%2 or c['scale'] != '1/90000'
                or len(c['sourcePts']) != n or c['sourcePts'] != clocks[shot][off:off+n]):
            raise ValueError((i,'noncontiguous source or split inside a pair'))
        for j,t in enumerate(c['sourcePts']):
            f = c['start']+j
            rows.append(dict(shot=shot,id=i,frame=f,sourcePts=t,sourceIndex=(off+j)//2,
                             file=f'{f:06}.jpg'))
        offsets[shot] += n
    if (frame != job['frames'] or frame-len(rows) != job['engineFrames']
            or offsets != cue.TOTALS or len({r['sourcePts'] for r in rows}) != 315):
        raise ValueError('Missing or duplicated game frames')
    return rows


def reviewed_source():
    assert sha(STUDY) == lock.STUDY_SHA
    study = read(STUDY)
    assert sha(CONTACT) == study['fullFrameLog'] and sha(P/'flight103.py') == study['flightDriver']
    limits = read(CONTACT)
    path = D/'game'/study['clip']
    evidence = read(path/'evidence.json')
    assert sha(path/'evidence.json') == study['evidence'] and evidence['silentVideoOnly']
    assert evidence['id'] == study['clip'] and evidence['sha256'] == study['source'] == limits['source']
    assert sha(path/evidence['name']) == study['source']
    return study, limits, path/evidence['name']


def prepare():
    if not __debug__:
        raise RuntimeError('Run with source checks enabled')
    gate_sha, gate = sha(GATE), read(GATE)
    plan, h = read(PLAN), sha(PLAN)
    assert read(P/'trials/103.json')['lockedPlan'] == h
    voice = cue.proofpath(103,h)
    pin = sha(voice)
    path, = (p for p in BASE.glob('timing-'+pin[:20]+'-*.json') if sha(p)==gate['timing'])
    job = read(path)
    check_gate(gate,job,sha(path),h,pin)
    film103.check_gate(gate,job,path,sha(path),read(voice)['samples'])
    # packets() verifies both copies of the source, guard timestamps, sheets,
    # pilot bridge, every voice take and the blind records. Never writes timing.
    current, poses = cue.packets()
    assert all(job[k]==v for k,v in current.items())
    assert sha(W/job['score']) == job['scoreSha']
    assert job['implementation']==sha(P/'cue103.py') and job['clock']==sha(P/'cue100.py')
    study, limits, movie = reviewed_source()
    assert job['flight']==study['flightDriver'] and job['study']==sha(STUDY)
    assert job['guide']==study['guide']['driver']==sha(P/'guide103.py')
    film103.check_clock(job,poses,limits)
    rows = layout(plan,job,limits)
    root, receipt = locations()
    decision = dict(crops={k:[s['viewport']] for k,s in limits['shots'].items()},
                    probes={k:s['probes'] for k,s in limits['shots'].items()},
                    source=plan['clip'],sourceSha=limits['source'],originalAudio=False,
                    scale='1/90000',speed=1,sourceAverageRate='30/1',outputRate='60/1',
                    placement='Two output frames per source. G3 continues through cue 55.',
                    study=sha(STUDY),fullFrameLog=sha(CONTACT),timelineSource=job['implementation'],
                    clock=job['clock'],detailSource=job['flight'])
    meta = dict(plan=h,timing=gate['timing'],voice=pin,voiceGate=gate_sha,
                impl=sha(METHOD),decision=decision,base=root.as_posix(),
                publicApproved=False,realtimePlayback=False)
    assert sha(GATE) == gate_sha
    return root,receipt,meta,rows,limits,movie,study['clock']


def pictures(file,limits,clock):
    import av
    with av.open(str(file)) as src:
        video, = src.streams
        assert (video.type,video.width,video.height,video.start_time)==('video',1920,1080,0)
        assert video.average_rate == clock['rate'] == 30
        assert video.time_base == Fraction(1,clock['scale']) == Fraction(1,90000)
        video.thread_count = 2
        for name in cue.GAMES:
            shot = limits['shots'][name]
            src.seek((shot['page']-2)*90000,stream=video,backward=True)
            decoded = checked_frames(src.decode(video),shot['pts'])
            for index,frame in enumerate(decoded):
                assert frame.pts==shot['pts'][index] and frame.time_base==video.time_base
                # panel checks full RGB, crop and both 9x9 medians against the reviewed extraction.
                yield name,index,frame.pts,flight103.panel(frame.to_image(),name,shot,index)


def paired_paths(root,a,b):
    if (root.resolve().parent != W.resolve() or not root.name.startswith('rush103-')
            or root.resolve().name != root.name or root.is_symlink()
            or a['frame']+1 != b['frame']
            or any(a[k]!=b[k] for k in ('id','shot','sourcePts','sourceIndex'))
            or any(r['file'] != f"{r['frame']:06}.jpg" for r in (a,b))):
        raise ValueError('Invalid local pair or workspace')
    return root/a['file'],root/b['file']


def write_pair(root,a,b,payload):
    """Only in a new private rush folder. Neither input is an external source path."""
    first, second = paired_paths(root,a,b)
    if os.path.lexists(first) or os.path.lexists(second):
        raise FileExistsError('Preserve existing rush entries')
    digest = sha256(payload).hexdigest()
    with first.open('xb') as f:
        f.write(payload)
    assert sha(first)==digest and first.stat().st_nlink==1
    os.link(first,second)
    assert first.samefile(second) and first.stat().st_nlink==2 and sha(first)==sha(second)==digest
    return digest


def verify(root,receipt,meta,rows):
    doc = read(receipt)
    assert all(doc[k]==v for k,v in meta.items())
    assert sha(receipt.with_suffix('.jpg'))==doc['sheetSha']
    frames = doc['frames']
    assert len(frames)==len(rows)==len(list(root.glob('*.jpg')))==630
    for expected,frame in zip(rows,frames,strict=True):
        assert all(frame[k]==v for k,v in expected.items())
    for a,b in zip(frames[::2],frames[1::2],strict=True):
        first,second = paired_paths(root,a,b)
        assert not first.is_symlink() and not second.is_symlink() and first.samefile(second)
        assert first.stat().st_nlink==2 and sha(first)==sha(second)==a['sha256']==b['sha256']
    assert doc['previews']==[r for r in frames if r['preview']]
    print(receipt,sha(receipt),len(frames),len(doc['previews']),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render',action='store_true')
    render = parser.parse_args().render
    root,receipt,meta,rows,limits,file,clock = prepare()
    if receipt.exists():
        verify(root,receipt,meta,rows)
        return
    if not render:
        print('Verified flight timeline only',len(rows),receipt)
        return
    from PIL import ImageChops, ImageStat
    from rush100 import sheet
    with reserve('rush103'):
        assert prepare()==(root,receipt,meta,rows,limits,file,clock)
        assert 103 not in excluded() and 103 in read(O/'status.json')['remaining']
        assert not (P/'delivery/103.json').exists() and not (O/'103').exists()
        assert not root.exists() and not receipt.exists() and not receipt.with_suffix('.jpg').exists()
        root.mkdir()
        trace, samples, previous = [], [], None
        pairs = zip(rows[::2],rows[1::2],strict=True)
        for (a,b),(name,j,t,image) in zip(pairs,pictures(file,limits,clock),strict=True):
            assert image.size==(984,984) and (name,j,t)==(a['shot'],a['sourceIndex'],a['sourcePts'])
            buffer = BytesIO()
            image.save(buffer,format='JPEG',quality=97,subsampling=0)
            digest = write_pair(root,a,b,buffer.getvalue())
            gray = image.crop((60,60,924,924)).convert('L').resize((96,96))
            change = None if j==0 else round(ImageStat.Stat(ImageChops.difference(previous,gray)).mean[0],3)
            previous = gray
            mark = j in limits['shots'][name]['detailIndices'] or (change or 0)>25
            if name=='G3' and (j in (107,108) or trace[-1]['id']!=a['id']):
                mark = True
            for rec,delta,preview in ((a,change,mark),(b,0.,False)):
                trace.append(dict(rec,sha256=digest,change=delta,preview=preview))
                if preview:
                    samples.append(trace[-1])
        assert len(trace)==630 and len({r['sourcePts'] for r in trace})==315
        signature = sheet(root,receipt.with_suffix('.jpg'),samples)
        assert sha(GATE)==meta['voiceGate'] and sha(PLAN)==meta['plan'] and sha(METHOD)==meta['impl']
        store(receipt,dict(**meta,frames=trace,previews=samples,sheetSha=signature))
        verify(root,receipt,meta,rows)


if __name__ == '__main__':
    main()
