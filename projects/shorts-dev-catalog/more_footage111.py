"""Inspect four different CC leads once. A survey is not an approved game shot."""
from fractions import Fraction
from pathlib import Path
import json
import os
import subprocess
import sys
import time

import watch130 as scout
from series import D, P, Q, W, read, sha, reserve, guard

SCRIPT=Path(__file__)
LIST=P/'trials/111-134-independent-leads.json'
PIN='0e784930b5f5eda83e76a8200e3b7753b824ee5431bbb7f480f077cb2e26b803'
WORKER=W/'new-footage111-worker.json'
WAIT=W/'new-footage111-wait.json'


def paths(row):
    root=Q/str(row['n'])
    key=row['clip']
    return D/'game'/key,root/f'source-{key}-start.json',root/f'source-{key}-result.json'


def metadata():
    if not __debug__ or sha(LIST)!=PIN:
        raise ValueError('Check reviewed source list')
    doc=read(LIST)
    assert all(sha(P/k)==v for k,v in doc['methods'].items()) and doc['localReviewOnly']
    assert not (doc['sourceAudio'] or doc['selected'] or doc['publicUseConfirmed'])
    assert [r['n'] for r in doc['rows']]==[111,111,111,134]
    return doc['rows']


def candidate(row):
    assert row in metadata()
    n,key=row['n'],row['clip']
    scout.media.studies.inputs(n)
    root=Q/str(n)
    prior=P/f'trials/{n}-reference-study.json'
    previous=root/'watch130-result.json'
    assert sha(prior)==row['previous'] and sha(previous)==row['previousHold']
    assert read(prior)['clip']!=key and read(previous)['status']=='hold'
    assert read(previous)['start']==sha(root/'watch130-start.json')
    query=D/'game'/row['query']
    file=Q/f'leads/{n}/{key}.json'
    assert sha(query)==row['querySha'] and sha(file)==row['lead']
    lead=read(file)
    hit,=[i for i in read(query)['items'] if i['id']==key]
    assert hit['title']==lead['title'] and hit['channel']==lead['author']
    assert hit['duration']==row['searchDuration'] and abs(hit['duration']-lead['duration'])<=1
    assert lead['id']==key and lead['url']=='https://www.youtube.com/watch?v='+key
    assert lead['license']==scout.media.CC and not lead['approved']
    assert all(lead[k]==v for k,v in row['credit'].items()) and lead['duration']==row['sourceDuration']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    fmt=row['silentVideo']
    assert fmt in lead['formats'] and (fmt['format_id'],fmt['fps']) in [('137',30),('299',60)]
    assert fmt['ext']=='mp4' and fmt['vcodec'].startswith('avc1.') and 0<fmt['filesize']<200000000
    return lead,fmt


def ready(row):
    folder,start,result=paths(row)
    return not any(p.exists() for p in (folder,start,result)) and not any(
        start.parent.glob('survey-'+row['clip']+'-*'))


def acquire(row,key,g):
    lead,fmt=candidate(row)
    folder,start,result=paths(row)
    n,clip=row['n'],row['clip']
    codec=fmt['format_id']
    video=folder/f'game-avc-{codec}.mp4'
    receipt=folder/'evidence.json'
    with reserve('silent-candidate-'+str(n)):
        for p in (WORKER,W/'worker.json',g.LEASE):
            rec=read(p)
            assert g.ours(rec) and rec['pid']==os.getpid()
        assert sha(SCRIPT)==key and scout.assembly.permitted(g) and ready(row)
        scout.media.create(start,dict(n=n,clip=clip,driver=key,study=PIN,at=time.time()))
        phase='refresh'
        try:
            with scout.setup(format=codec,outtmpl=str(video),overwrites=False,continuedl=False,
                             logger=scout.media.Quiet()) as y:
                y.params.update(retries=0,extractor_retries=0)
                fresh=y.extract_info(lead['url'],download=False)
                scout.inspect_source(lead,fmt,fresh)
                assert (lead,fmt)==candidate(row) and sha(SCRIPT)==key and scout.assembly.permitted(g)
                phase='transfer'
                folder.mkdir()
                y.process_info(fresh)
            phase='verify'
            assert video.is_file() and video.resolve()==video
            data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate','-of','json',str(video)],
                timeout=30,stderr=subprocess.DEVNULL))
            scout.inspect_file(lead,fmt,data,video.stat().st_size)
            scout.media.create(receipt,dict(row['credit'],name=video.name,sha256=sha(video),
                probe=data,muted=True,format=codec,study=PIN,localReviewOnly=True,
                publicUseConfirmed=False,selected=False,humanApproved=False))
        except Exception as error:
            scout.media.create(result,dict(start=sha(start),status='hold',phase=phase,
                                          reason=scout.media.reason(error)))
            return
    assert (lead,fmt)==candidate(row) and sha(SCRIPT)==key and scout.assembly.permitted(g)
    step=Fraction(data['format']['duration'])/64
    scout.survey.game(n,clip,str(step/2),str(step*64),str(step))
    sheet,=start.parent.glob('survey-'+clip+'-*.json')
    doc=read(sheet)
    assert len(doc['times'])==64 and not doc['continuous'] and doc['file']==sha(video)
    assert doc['sheet']==sha(sheet.with_suffix('.jpg'))
    scout.media.create(result,dict(start=sha(start),status='sampled',survey=sha(sheet),evidence=sha(receipt)))


def once(key):
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for row in metadata():
            while scout.assembly.permitted(g) and sha(SCRIPT)==key:
                if not ready(row):
                    break
                if (W/'voice112-wait.json').exists() or not scout.assembly.studies.idle(g):
                    time.sleep(19)
                    continue
                worker=g.SingleWorker(path=WORKER)
                worker.acquire()
                try:
                    if any(p!=WORKER for p in W.glob('*worker.json')) or g.busy_reason():
                        time.sleep(2)
                        continue
                    acquire(row,key,g)
                    print(row['n'],row['clip'],read(paths(row)[2])['status'],flush=True)
                finally:
                    worker.close()
                break
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    key=sha(SCRIPT)
    if not sys.argv[1:]:
        for row in metadata():
            print(row['n'],candidate(row)[0]['id'],ready(row))
        print(key)
    elif sys.argv[1:]==['--once',key]:
        once(key)
    else:
        raise SystemExit('Read-only or --once and exact SHA-256')
