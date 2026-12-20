"""Local follow-up on the instrument and block examples. No draft or delivery changes."""
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import inspect112 as blocks
import watch130 as scout
from series import D, P, Q, W, guard, read, reserve, sha

SCRIPT = Path(__file__)
WORKER = W/'observe-pair-worker.json'
WAIT = W/'observe-pair-wait.json'
PINS = {
    'trials/111-instrument-candidate.json':'ebaa0996257d093730921527941567898343f6a60801b9066b3e2ecead74bb9b',
    'trials/112-observation-v1.json':'2e326127f474c1bf067c73aebaaa6b916a269b5e1c056f0d6b38c6286cf6fea6',
    'watch130.py':'367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319',
    'inspect112.py':'fb86838d2c076468bbb067b2e9d52f1ee5cf306bb544e0d7432862b280c53505',
}
SOURCE = P/'trials/111-instrument-candidate.json'
START = Q/'111/instrument-candidate-start.json'
RESULT = Q/'111/instrument-candidate-result.json'
MINE = Q/'112/mining-windows-start.json'


def check():
    if not __debug__ or any(sha(P/k)!=v for k,v in {**PINS,**scout.PROGRAMS}.items()):
        raise ValueError('Updated source')


def instrument():
    check()
    scout.media.studies.inputs(111)
    info = read(SOURCE)
    old = P/'trials/111-observation-v1.json'
    assert sha(old)==info['prior'] and not read(old)['selected']
    clip = info['clip']
    assert clip=='tZQZP0a1jBI' and not info['selected'] and not info['originalAudio']
    proof = Q/f'leads/111/{clip}.json'
    query = D/'game'/info['query']
    assert sha(proof)==info['lead'] and sha(query)==info['querySha']
    lead = read(proof)
    assert any(i['id']==clip and i['channel']==lead['author'] for i in read(query)['items'])
    assert all(lead[k]==v for k,v in info['credit'].items()) and lead['license']==scout.media.CC
    assert lead['id']==clip and not lead['approved'] and lead['duration']==181
    assert not any(clip in f.read_text('utf8') for f in (P/'plans').glob('*.json'))
    fmt = info['formatCandidate']
    assert fmt in lead['formats'] and (fmt['format_id'],fmt['fps'],fmt['filesize'])==('137',30,7294625)
    return lead, fmt


def load_game(g, key):
    lead, fmt = instrument()
    clip = lead['id']
    folder = D/'game'/clip
    video = folder/'game-avc-137.mp4'
    receipt = folder/'evidence.json'
    if any(p.exists() for p in (folder,START,RESULT)) or any(START.parent.glob(f'survey-{clip}-*')):
        raise FileExistsError('Inspect previous source study')
    with reserve('instrument-111'):
        for p in (WORKER, W/'worker.json', g.LEASE):
            rec = read(p)
            assert g.ours(rec) and rec['pid']==os.getpid()
        assert sha(SCRIPT)==key and scout.assembly.permitted(g)
        scout.media.create(START,dict(driver=key,source=sha(SOURCE),at=time.time()))
        phase = 'refresh'
        try:
            with scout.setup(format='137',outtmpl=str(video),overwrites=False,continuedl=False,
                             logger=scout.media.Quiet()) as y:
                y.params.update(retries=0,extractor_retries=0)
                fresh = y.extract_info(lead['url'],download=False)
                scout.inspect_source(lead,fmt,fresh)
                assert (lead,fmt)==instrument() and sha(SCRIPT)==key and scout.assembly.permitted(g)
                phase = 'acquire'
                folder.mkdir()
                y.process_info(fresh)
            phase = 'verify'
            assert video.is_file() and video.resolve().parent==folder.absolute()
            data = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate','-of','json',str(video)],
                timeout=30,stderr=subprocess.DEVNULL))
            scout.inspect_file(lead,fmt,data,video.stat().st_size)
            scout.media.create(receipt,dict(read(SOURCE)['credit'],name=video.name,sha256=sha(video),
                probe=data,muted=True,format='137',study=sha(SOURCE),localReviewOnly=True,
                publicUseConfirmed=False,selected=False,humanApproved=False))
        except Exception as error:
            scout.media.create(RESULT,dict(start=sha(START),status='hold',phase=phase,
                                         reason=scout.media.reason(error)))
            return
    assert (lead,fmt)==instrument() and sha(SCRIPT)==key and scout.assembly.permitted(g)
    step = Fraction(lead['duration'],64)
    scout.survey.game(111,clip,str(step/2),str(lead['duration']),str(step))
    sheet, = START.parent.glob('survey-'+clip+'-*.json')
    doc = read(sheet)
    assert len(doc['times'])==64 and doc['file']==sha(video) and doc['sheet']==sha(sheet.with_suffix('.jpg'))
    scout.media.create(RESULT,dict(start=sha(START),status='sampled',survey=sha(sheet),evidence=sha(receipt)))


def run(key):
    check()
    g = guard()
    wait = g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        for n in (112,111):
            while scout.assembly.permitted(g) and sha(SCRIPT)==key:
                if any((W/(s+'-wait.json')).exists() for s in scout.PRIORITY) or not scout.assembly.studies.idle(g):
                    time.sleep(19)
                    continue
                worker = g.SingleWorker(path=WORKER)
                worker.acquire()
                try:
                    if any(p!=WORKER for p in W.glob('*worker.json')) or g.busy_reason():
                        continue
                    check()
                    if n==112:
                        scout.media.studies.inputs(112)
                        path = blocks.output(blocks.prepare()[0])
                        if not blocks.previous(path) and not MINE.exists():
                            scout.media.create(MINE,dict(at=time.time(),driver=key,inputs=PINS))
                            blocks.run(blocks.PIN)
                        print(112,sha(path),flush=True)
                    else:
                        load_game(g,key)
                        print(111,read(RESULT)['status'],flush=True)
                except Exception as error:
                    print(time.ctime(),n,'Inspect',type(error).__name__,flush=True)
                finally:
                    worker.close()
                break
            else:
                return
    finally:
        wait.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        print(sha(SCRIPT),instrument()[0]['title'],blocks.run())
    elif len(sys.argv)==3 and sys.argv[1]=='--once' and sys.argv[2]==sha(SCRIPT):
        run(sys.argv[2])
    else:
        raise SystemExit('Omit arguments for metadata, or use --once and the exact driver digest')
