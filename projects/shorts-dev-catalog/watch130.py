"""Check three muted game candidates against their studies, then sample each on the local queue."""
import json
import os
import subprocess
import sys
import time
from fractions import Fraction

import assembly100 as assembly
import media_recovery113 as media
import survey
from cc_sources import setup
from series import D, P, Q, W, guard, read, reserve, sha

DRIVER = P/'watch130.py'
WAIT = W/'watch130-wait.json'
WORKER = W/'watch130-worker.json'
STUDIES = {
    130: '985bbfeff9889a27fd1d4d918e96fe91aac57f191db4659a0667e9ba0336d94b',
    131: '867249562cc3de6cf27f3ebd1783a14f77420a00a8a9bb84abcc3f3afced223b',
    132: 'e409c274feb719cf4ae053b0d167b9122c63b7ff0eba0dd15cf2a483e6adb569',
}
PRIORITY = ('paired100','assembly103','voice106','retry-pilots','candidate-checks')
PROGRAMS = {
    'cc_sources.py':'f7774b5cc23270ab710bb23d41362470e255fd861787e84b6da42a09897a3659',
    'survey.py':'a7fa1622d8a33bccd779e6be44d3e34c27578fe2b79b7fea224bf0205f89e560',
    'media_recovery113.py':'243b890fa724e5d4741483be41c5cc1c090c32f99bdd36e963e738dfa25ba458',
    'next_studies.py':'9fb33760144011b3e313348f7cf61987ca92f56db23176467b520fdee33d69d1',
}


def candidate(n):
    media.studies.inputs(n)
    path = P/f'trials/{n}-reference-study.json'
    assert sha(path)==STUDIES[n] and all(sha(P/k)==h for k,h in PROGRAMS.items())
    doc = read(path)
    clip = doc['clip']
    meta = Q/f'leads/{n}/{clip}.json'
    query = D/'game'/doc['query']
    assert doc['lead']==sha(meta) and doc['querySha']==sha(query)
    assert doc['n']==n and doc['localReviewOnly'] and not doc['selected']
    assert doc['reference']['survey']==sha(Q/str(n)/'reference-survey.json')
    lead = read(meta)
    assert any(row['id']==clip and row['channel']==lead['author'] for row in read(query)['items'])
    assert not any(clip in path.read_text('utf8') for path in (P/'plans').glob('*.json'))
    assert lead['id']==clip and lead['url']=='https://www.youtube.com/watch?v='+clip
    assert lead['license']==media.CC and not lead['approved']
    assert lead['duration'] in range(65,2401) and all(lead[k]==v for k,v in doc['credit'].items())
    fmt = doc['formatCandidate']
    assert fmt in lead['formats'] and fmt['format_id']=='299' and fmt['fps']==60
    assert 0<fmt['filesize']<500000000 and fmt['vcodec'].startswith('avc1.')
    return lead, fmt


def inspect_source(lead, fmt, info):
    assert info['availability']=='public' and not any(info.get(k) for k in
        ('age_limit','is_live','has_drm','requested_formats'))
    assert all(info[k]==lead[k] for k in ('id','title','duration','license'))
    assert info['uploader']==lead['author'] and info['channel_url']==lead['channel']
    assert info['webpage_url']==lead['url'] and info['license']==media.CC
    assert all(info[k]==fmt[k] for k in ('format_id','vcodec','filesize','ext','fps'))
    assert (info['width'],info['height'],info['acodec'],info['protocol'])==(1920,1080,'none','https')


def inspect_file(lead, fmt, probe, size):
    assert size==fmt['filesize']
    stream, = probe['streams']
    assert (stream['codec_type'],stream['codec_name'],stream['width'],stream['height'])==('video','h264',1920,1080)
    assert abs(float(Fraction(stream['avg_frame_rate']))-fmt['fps'])<.1
    assert abs(float(probe['format']['duration'])-lead['duration'])<1


def fresh(n):
    root = Q/str(n)
    if any(root.glob('watch130-*.json')):
        return False
    lead, _ = candidate(n)
    return media.inventory(D/'game'/lead['id'])=='absent' and not any(root.glob('survey-'+lead['id']+'-*'))


def record(n, key, g):
    lead, fmt = candidate(n)
    clip = lead['id']
    root = Q/str(n)
    folder = D/'game'/clip
    dst = folder/'game-avc-299.mp4'
    start = root/'watch130-start.json'
    result = root/'watch130-result.json'
    phase = 'refresh'
    with reserve('silent-candidate-'+str(n)):
        if not assembly.permitted(g) or not fresh(n) or sha(DRIVER)!=key:
            return
        for path in (WORKER, W/'worker.json', g.LEASE):
            ticket = read(path)
            assert g.ours(ticket) and ticket['pid']==os.getpid()
        media.create(start,dict(n=n,at=time.time(),driver=key,study=STUDIES[n],clip=clip))
        try:
            with setup(format='299',outtmpl=str(dst),overwrites=False,continuedl=False,logger=media.Quiet()) as y:
                y.params.update(retries=0, extractor_retries=0)
                info = y.extract_info(lead['url'],download=False)
                inspect_source(lead,fmt,info)
                assert assembly.permitted(g) and candidate(n)==(lead,fmt) and sha(DRIVER)==key
                phase = 'transfer'
                folder.mkdir()
                y.process_info(info)
            phase = 'measure'
            assert dst.is_file() and dst.resolve().parent==folder.absolute()
            data = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate',
                '-of','json',str(dst)],stderr=subprocess.DEVNULL,timeout=60))
            inspect_file(lead,fmt,data,dst.stat().st_size)
            evidence = folder/'evidence.json'
            info = {k:lead[k] for k in ('id','title','author','channel','url','license')}
            media.create(evidence,dict(info,name=dst.name,sha256=sha(dst),probe=data,format='299',
                muted=True,study=STUDIES[n],localReviewOnly=True,publicUseConfirmed=False,
                selected=False,humanApproved=False))
        except Exception as e:
            media.create(result,dict(status='hold',phase=phase,reason=media.reason(e),start=sha(start)))
            return
    if not assembly.permitted(g) or sha(DRIVER)!=key:
        return
    step = Fraction(lead['duration'],64)
    survey.game(n,clip,str(step/2),str(lead['duration']),str(step))
    file, = root.glob('survey-'+clip+'-*.json')
    doc = read(file)
    assert doc['file']==sha(dst) and len(doc['times'])==64 and not doc['continuous']
    assert doc['sheet']==sha(file.with_suffix('.jpg'))
    media.create(result,dict(status='sampled',start=sha(start),evidence=sha(evidence),survey=sha(file)))


def run(key):
    g = guard()
    wait = g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        for n in STUDIES:
            while assembly.permitted(g) and sha(DRIVER)==key:
                if any((W/(s+'-wait.json')).exists() for s in PRIORITY) or not assembly.studies.idle(g):
                    time.sleep(25)
                    continue
                worker = g.SingleWorker(path=WORKER)
                worker.acquire()
                try:
                    if any(p!=WORKER for p in W.glob('*worker.json')) or g.busy_reason():
                        time.sleep(1)
                        continue
                    if fresh(n):
                        record(n,key,g)
                    print(n,read(Q/str(n)/'watch130-result.json')['status'],flush=True)
                except Exception as error:
                    print(n,'Inspect',type(error).__name__,flush=True)
                finally:
                    worker.close()
                break
            else:
                return
    finally:
        wait.close()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Verification required')
    if not sys.argv[1:]:
        print(sha(DRIVER),[(n,fresh(n))for n in STUDIES])
    elif len(sys.argv)==3 and sys.argv[1]=='--once' and sys.argv[2]==sha(DRIVER):
        run(sys.argv[2])
    else:
        raise SystemExit('No arguments for inventory, or --once and the pinned driver hash')
