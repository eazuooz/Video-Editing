"""One guarded 103 pass up to the review sheets. No encoding or approval.

Launch with Invoke-ProductionJob.ps1 for shorts-dev-catalog v1 and Python -B.
No arguments checks the pinned inputs. --once SHA256 binds the source record.
"""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time

import run_remaining as queue
import study_queue as studies
from series import P, Q, W, R, O, disk, guard, read, reserve, sha

ROOT = Q/'103'
GATE = P/'trials/103-voice-gate.json'
SOURCE = P/'trials/103-assembly-source-v1.json'
WAIT = W/'assembly103-wait.json'
ACTIVE = W/'assembly103-worker.json'
PROGRAMS = (
    'assembly103.py','film103.py','rush103.py','edit103.py','layout103.py',
    'guide103.py','score103.py','flight103.py','cue103.py','select103.py',
    'scatter103.py','section103.py','horizon103.py','guide100.py','cue100.py',
    'layout100.py','lock103.py','pilot103.py','rush100.py','run_remaining.py',
    'series.py','narrate.py','study_queue.py','queued_pilots.py','trials/remaining98-programs.json',
)
PINS = dict(plan='638afbbd582c955909dc26ebf6257d8b81f623c5f2822fb5e5445ebc60b132cf',
            voice='689921a61987e6d49f50a3a04a7eaa8c9f6a1d04704e420f13e737822553fb11',
            audit='bd7bdae778eb19ca1edd5c2e0cec293a8f159f67012e907b244985715814d649',
            timing='87de3e0fabe6acd1572c6293cdc955ac2a130142eaf8d2fae42d2820bb63391a',
            scoreSha='337bbbe8050a5cf343a04c32f58e11b74ded86e2b4ad032ba1d1283c564ba5c5')
TIMING = ROOT/'timing-689921a61987e6d49f50-3ad7ecd0e0b6.json'
STEPS = (('film103.py',''),('rush103.py','--render'),('edit103.py','preview'),
         ('edit103.py','mix'),('assembly103.py','inspection'))
PER_SHEET = 24


def check_record(record,gate_hash):
    if (record['n']!=103 or record['voiceGate']!=gate_hash
            or any(record[k]!=v for k,v in PINS.items())
            or not set(PROGRAMS)<=record['programs'].keys()):
        raise ValueError('Incomplete source pins or different approval')
    for name,digest in record['programs'].items():
        path = P/name
        if not path.resolve().is_relative_to(P.resolve()) or sha(path)!=digest:
            raise ValueError('Changed assembly input '+name)


def check_scope(fingerprint):
    if not __debug__ or sha(SOURCE)!=fingerprint:
        raise ValueError('Use enabled checks and the reviewed source SHA')
    disk()
    check_record(read(SOURCE),sha(GATE))
    assert all(sha(P/k)==v for k,v in read(P/'trials/remaining98-programs.json').items())
    assert 103 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(103)
    assert not (P/'delivery/103.json').exists() and not (O/'103').exists()
    assert sha(P/'plans/103.json')==PINS['plan'] and sha(TIMING)==PINS['timing']
    gate,job = read(GATE),read(TIMING)
    assert all(gate[k]==v for k,v in PINS.items())
    voice = ROOT/('voice-'+PINS['plan']+'.json')
    prefix = PINS['voice'][:20]
    audit = ROOT/('blind-'+prefix)/'audit.json'
    monitor = ROOT/('monitor-'+prefix)/'inputs.json'
    assert sha(voice)==PINS['voice'] and sha(audit)==PINS['audit']
    assert sha(monitor)==gate['monitor'] and read(monitor)['monitor']==gate['rawMonitor']
    assert job['score']=='score-'+PINS['scoreSha'][:20]+'.jsonl' and sha(W/job['score'])==PINS['scoreSha']
    assert not job['shortages'] and job['frames']==job['engineFrames']+630==6327
    assert (job['nativeImages'],job['gameFrames'],job['uniqueGameFrames'])==(1971,630,315)
    # The capture and panel drivers revalidate the PCM, decoded flight and
    # pilot images in their own jobs. No timing writer runs during status.
    import film103
    import edit103
    film103.check_gate(gate,job,TIMING,PINS['timing'],read(voice)['samples'])
    assert not gate['humanApproved'] and not gate['mixedListening']
    for line,c in zip(read(P/'plans/103.json')['lines'],job['cues'],strict=True):
        text = edit103.written(line,'en',c['count'])
        if len(text)>36 or 60*len(text)>18*c['count']:
            raise ValueError(('Check English reading time before assembly',line['id']))
    assert read(voice)['samples']==2378880 and sha(SOURCE)==fingerprint
    return job


def permitted(g):
    return queue.session.is_file() and not queue.stop.exists() and g.alive(read(queue.session))


def clear(g,claimed=False):
    # recut100_v3 uses recut100-load-wait, paired100_v3 uses paired100-wait.
    # Recheck after claiming our worker so another queue cannot slip between.
    if (not permitted(g) or studies.WAIT.exists() or any(W.glob('*100*-wait.json'))
            or studies.earlier.WAIT.exists() or g.LEASE.exists()
            or any(p!=queue.session for p in W.glob('*-session.json'))
            or any(not claimed or p!=ACTIVE for p in W.glob('*worker.json'))
            or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()):
        return False
    if not claimed:
        return studies.idle(g)
    status = read(queue.state)
    return (status['mode'] in ('waiting-for-verified-inputs','waiting-for-current-worker')
            and not status.get('job') and not g.busy_reason())


def samples(cues):
    """Cover both sides of speech edges, all native flight frames and motion landmarks."""
    points = []
    for c in cues:
        i,end = c['id'],c['count']-1
        local = {0,end,end//2}
        for key in ('start','end','release'):
            edge = c['edges'][key]
            local.update((max(0,edge-1),min(end,edge)))
        if 'sourcePts' in c:
            local.update(range(0,end+1,2))
        else:
            clock = c['clockFrames']
            ticks = {0,15,30,45,60}
            if 27<=i<=30:
                # Eight contributions per line. Sample either side of the count change.
                ticks.update((8,23,38,53))
                ticks.update(t-1 for t in tuple(ticks) if t)
            if 34<=i<=37:
                ticks.update(range(0,61,5))
            for tick in ticks.intersection(clock):
                local.add(clock.index(tick))
        if min(local)<0 or max(local)>end:
            raise ValueError('Sample outside cue '+str(i))
        points.extend([i,c['start']+t] for t in sorted(local))
    return points


def check_capture(data,gate_hash,job):
    meta = data['inputs']
    if (meta['plan']!=job['plan'] or meta['voiceGate']!=gate_hash
            or meta['timing']!=PINS['timing'] or meta['runner']!=sha(P/'film103.py')
            or data['config']['score']!=job['scoreSha'] or data['shown']!=job['engineFrames']
            or data['config']['count']!=job['nativeImages']
            or set(data['hashes'])!={f'{i:05}.png' for i in range(job['nativeImages'])}
            or data['maxError']>2 or data['pixelChecks']<job['nativeImages']
            or data['visualReview'] is not False or data['final'] is not False):
        raise ValueError('Unrelated or incomplete sky capture')


def grid_record(folder,fingerprint,job,pages):
    return dict(n=103,source=fingerprint,driver=sha(Path(__file__)),voiceGate=sha(GATE),
                timing=PINS['timing'],scoreSha=job['scoreSha'],inputs=sha(folder/'inputs.json'),
                preview=sha(folder/'preview.json'),levels=sha(folder/'levels.json'),
                samples=samples(job['cues']),sheets=pages,fullPlayback=False,
                mixedListening=False,humanApproved=False,encoded=False)


def inspect(fingerprint):
    from PIL import Image,ImageDraw
    import edit103 as edit
    with reserve('inspection-103'):
        job = check_scope(fingerprint)
        edit.configure()
        edit.unchanged()
        edit.preview_check()
        edit.verify_mix()
        assert job==edit.timeline and not read(edit.qa/'english.json')['holds']
        rows = samples(job['cues'])
        pages = {}
        for first in range(0,len(rows),PER_SHEET):
            group = rows[first:first+PER_SHEET]
            sheet = Image.new('RGB',(4*375,399*((len(group)+3)//4)),'#101d32')
            draw = ImageDraw.Draw(sheet)
            for pos,(i,f) in enumerate(group):
                c = job['cues'][i-1]
                frame = edit.material(c,f)
                assert frame.size==(984,984)
                x,y = pos%4*375,pos//4*399
                sheet.paste(frame.resize((375,375),Image.Resampling.LANCZOS),(x,y))
                j = f-c['start']
                mark = ('pts '+str(c['sourcePts'][j]) if 'sourcePts' in c
                        else 'tick '+str(c['clockFrames'][j]))
                draw.text((x+4,y+378),f"{i:02} {c['shot']}   +{j}   frame {f}   {mark}")
            path = edit.qa/f'sequence-{first//PER_SHEET:02}.jpg'
            with path.open('xb') as output:
                sheet.save(output,format='JPEG',quality=96,subsampling=0)
            pages[path.name] = sha(path)
        edit.unchanged()
        assert sha(SOURCE)==fingerprint
        write_once(edit.qa/'inspection.json',grid_record(edit.qa,fingerprint,job,pages))

def single(paths):
    matches = list(paths)
    if len(matches)>1:
        raise ValueError('Ambiguous outputs '+str(matches))
    return matches[0] if matches else None


def result(index,job,fingerprint):
    """Only recognise a result from this capture, timing, guide and approval."""
    import rush103
    capture = single(ROOT.glob('capture-film103-*.json'))
    if index==0:
        if capture is not None:
            assert capture.name.endswith('-'+PINS['timing'][:12]+'.json')
            check_capture(read(capture),sha(GATE),job)
        return capture
    base,receipt = rush103.locations()
    if index==1:
        if not receipt.exists():
            return None
        doc = read(receipt)
        assert doc['base']==base.as_posix() and doc['impl']==sha(P/'rush103.py')
        assert doc['voiceGate']==sha(GATE) and doc['timing']==PINS['timing']
        assert doc['plan']==job['plan'] and doc['voice']==job['voice']
        assert doc['sheetSha']==sha(receipt.with_suffix('.jpg'))
        assert len(doc['frames'])==630 and len({row['sourcePts'] for row in doc['frames']})==315
        return receipt
    folder = single(ROOT.glob('edition-*'))
    if folder is None:
        return None
    import edit103
    inputs = folder/'inputs.json'
    pins = read(inputs)
    key = sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]
    assert folder.name=='edition-'+key and pins['n']==103
    assert pins['capture']==sha(capture) and pins['panels']==sha(receipt)
    assert pins['sources']==edit103.source_pins() and pins['voiceGate']==sha(GATE)
    assert all(pins[k]==PINS[k] for k in ('plan','voice','timing'))
    file = folder/('preview.json','levels.json','inspection.json')[index-2]
    if not file.exists():
        return None
    data = read(file)
    if index==2:
        assert data['inputs']==sha(inputs) and data['sheet']==sha(folder/'proof.jpg')
        assert data['english']==sha(folder/'english.json') and not read(folder/'english.json')['holds']
        assert data['subtitles']==sha(folder/'subtitles.json')
        assert set(data['images'])=={f'{s}-{i:02}.png' for i in range(55) for s in ('check','phone')}
        assert all(sha(folder/k)==v for k,v in data['images'].items())
    elif index==3:
        assert data['plan']==job['plan'] and data['frames']==job['frames']*800
        assert [r['source'] for r in data['items']]==[r['sha256'] for r in job['cues']]
        assert float(data['final']['input_tp'])<=-1.5
    elif index==4:
        count = (len(samples(job['cues']))+PER_SHEET-1)//PER_SHEET
        pages = {f'sequence-{i:02}.jpg':sha(folder/f'sequence-{i:02}.jpg') for i in range(count)}
        assert data==grid_record(folder,fingerprint,job,pages)
    return file


def write_once(path,record):
    with path.open('x',encoding='utf8',newline='\n') as out:
        json.dump(record,out,indent=2,allow_nan=False)
        out.write('\n')


def launch(index,g,worker,fingerprint):
    job = check_scope(fingerprint)
    name,arg = STEPS[index]
    key = f'assembly103-{PINS["timing"][:16]}-{index}'
    marker,finished = (ROOT/(key+suffix+'.json') for suffix in ('-launch','-result'))
    previous = [sha(result(i,job,fingerprint)) for i in range(index)]
    tag = dict(n=103,source=fingerprint,driver=sha(Path(__file__)),step=index,
               method=sha(P/name),mode=arg,gate=sha(GATE),previous=previous)
    if finished.exists():
        record = read(finished)
        path = result(index,job,fingerprint)
        assert record['launch']==sha(marker) and read(marker)['inputs']==tag
        assert record['result']==path.relative_to(ROOT).as_posix() and record['sha256']==sha(path)
        return True
    if marker.exists() or result(index,job,fingerprint) is not None:
        raise FileExistsError('Inspect incomplete or unowned stage '+key)
    if index==1:
        import rush103
        base,receipt = rush103.locations()
        if base.exists() or receipt.with_suffix('.jpg').exists():
            raise FileExistsError('Inspect partial flight panels')
    if index==2 and any(ROOT.glob('edition-*')):
        raise FileExistsError('Inspect prior preview before writing a new edition')
    if not clear(g,claimed=True):
        return False
    write_once(marker,dict(inputs=tag,at=time.time()))
    print(time.ctime(),name,arg,flush=True)
    if index==4:
        inspect(fingerprint)
    else:
        args = [sys.executable,'-B','-u','-X','utf8',P/name]
        if arg:
            args.append(arg)
        proc = subprocess.Popen(args,cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(proc.pid),step=index)
        finally:
            code = proc.wait()
        worker.update(child=None)
        if code:
            raise RuntimeError((name,arg,code))
    assert check_scope(fingerprint)==job and read(marker)['inputs']==tag
    path = result(index,job,fingerprint)
    if path is None:
        raise FileNotFoundError('Missing output for '+key)
    write_once(finished,dict(launch=sha(marker),result=path.relative_to(ROOT).as_posix(),sha256=sha(path)))
    print(path,sha(path),flush=True)
    return True


def once(fingerprint):
    check_scope(fingerprint)
    g = guard()
    wait = g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        for index in range(len(STEPS)):
            while permitted(g):
                if clear(g):
                    task = g.SingleWorker(path=ACTIVE)
                    task.acquire()
                    try:
                        if clear(g,claimed=True) and launch(index,g,task,fingerprint):
                            break
                    finally:
                        task.close()
                time.sleep(12)
            else:
                return
    finally:
        wait.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        digest = sha(SOURCE)
        current = check_scope(digest)
        print('Checked',digest,'inspection samples',len(samples(current['cues'])))
        for i,stage in enumerate(STEPS):
            print(stage,result(i,current,digest))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('No arguments for status, --once <source SHA256> for the guarded pass')
