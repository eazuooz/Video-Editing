"""Complete the three recorded local checks after a clean automatic replay."""
from pathlib import Path
import sys
import time
import wave

import staged100 as stage
import release100 as release
from series import W, P, O, guard, read, reserve, sha, store

QA = stage.QA
LISTEN = P/'trials/100-listening-v1.json'
PICTURE = P/'trials/100-picture-review-v1.json'
RECEIPT = P/'delivery/100.json'
AUDIO = QA/'listen-24k.wav'


def evidence():
    if not __debug__ or sha(LISTEN)!='fcfc44bdd517629776b2bcd7d840135016ec423f0055eb49af2cfb3317b6033f':
        raise ValueError('Verify the listening record')
    s = read(LISTEN)
    assert s['method']==sha(P/'staged100.py') and s['picture']==sha(PICTURE)
    assert s['source']==sha(AUDIO)==read(QA/'listening-source.json')['pcm']
    assert all(sha(QA/k)==h for k,h in s['inputs'].items())
    pic = read(PICTURE)
    assert pic['edition']==QA.name and pic['validation']==sha(QA/'validation.json')
    assert read(QA/'compare.json')['result']==pic['captioned']
    assert read(QA/'continuity.json')['review']==[[64,146.383,147.183]]
    release.listened(AUDIO,9640,s['slices'])
    with wave.open(str(AUDIO),'rb') as audio:
        for row in s['extra']:
            audio.setpos(row['start']*24000)
            samples=audio.readframes(row['samples'])
            assert len(samples)==row['samples']*2 and release.hashlib.sha256(samples).hexdigest()==row['pcm']
    changed = [str(i) for i,r in enumerate(read(QA/'mix-readback/audit.json')['records'],1) if not r['same']]
    assert changed==list(s['readbackChecks'])
    return s,pic


def valid(player):
    return (player['decoded']==9640 and player['dropped']==0 and not player['drops']
        and player['callbacks']>=9639 and player['rate']==1 and player['ended']
        and player['audioBytes']>0 and player['outputMuted'] and not player['humanPlayback']
        and [k for k,_ in player['events']]==['playing','pause','ended']
        and abs(player['elapsed']-9640/60)<3 and player['dimensions']==[1080,1920])


def after_playback():
    s,pic=evidence()
    assert sha(stage.FIRST)==stage.ORIGINAL==s['firstPlayback']
    assert read(stage.FIRST)['drops']==[[.920017,2]]
    player=read(stage.PLAYER)
    if not valid(player):
        raise ValueError('Inspect replay before adding episode 100')
    assert player['method']==sha(P/'probe_catalog.cjs') and player['validation']==pic['validation']
    assert player['sha']==pic['captioned'] and player['source']==sha(O/'100/player.html')
    assert player['mode']=='player' and player['src']==(O/'100/captioned.mp4').as_uri()
    assert read(stage.FIRST)['source']==player['source'] and read(stage.FIRST)['sha']==pic['captioned']
    ev={key:pic[key] for key in ('captioned','inspection','inspectedAt375','shots375')}
    ev.update(inputs={**s['inputs'],'player-playback.json':sha(stage.PLAYER)},
        cueReview=sha(release.ASSEMBLY),listeningRecord=sha(LISTEN),listening=s['listening'],
        slices=s['slices'],extraListens=[r['start'] for r in s['extra']],extraWindows=s['extra'],
        readbackChecks=s['readbackChecks'],readbackDifferences=list(map(int,s['readbackChecks'])),
        recheckedPauses=read(QA/'continuity.json')['review'],firstPlayback=stage.ORIGINAL,
        reviewMethod=sha(Path(__file__)),replayMethod=s['method'])
    ev['inspection']+=' 참고작 B45와의 대응 시트와 게임 표지, 한영 자막 각 70구간과 설명 끝의 음악 크레딧을 대조했다.'
    doc=s['initialReview']
    doc.update(n=100,plan=pic['plan'],viewerQuestion=pic['viewerQuestion'],answer=pic['answer'],
        tests=pic['tests'],holds=[],humanApproved=False,humanListening=False,uploaded=False,evidence=ev)
    doc['passes'][2]['recheck']+=(' 동일한 로컬 파일을 음소거로 1배속 재생했다. '
        f"{player['elapsed']:.2f}초 동안 9,640장을 디코드했다. 표시 누락은 0장이다.")
    return doc


def once(key):
    g=guard()
    assert not RECEIPT.exists() and not release.VIEWER.exists()
    wait=g.SingleWorker(path=W/'deliver100-wait.json')
    wait.acquire()
    try:
        while stage.assembly.permitted(g) and sha(Path(__file__))==key:
            if (W/'staged100-wait.json').exists():
                time.sleep(12)
                continue
            if not stage.PLAYER.is_file() or not stage.FIRST.is_file() or not valid(read(stage.PLAYER)):
                raise ValueError('Inspect player proof')
            if not stage.assembly.studies.idle(g):
                time.sleep(16)
                continue
            path=W/'deliver100-worker.json'
            ticket=g.SingleWorker(path=path)
            ticket.acquire()
            try:
                if any(p!=path for p in W.glob('*worker.json')) or g.busy_reason():
                    time.sleep(1)
                    continue
                with reserve('release-local-100'), stage.review():
                    assert stage.assembly.permitted(g) and not RECEIPT.exists() and not release.VIEWER.exists()
                    doc=after_playback()
                    checked=release.packet.check_master()
                    release.validate_review(doc,checked)
                    store(release.VIEWER,doc)
                    print('Reviewed',sha(release.VIEWER),flush=True)
                    release.publish_local(sha(release.VIEWER))
                return
            finally:
                ticket.close()
    finally:
        wait.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    if not sys.argv[1:]:
        data,_=evidence()
        print(key,len(data['slices']),len(data['readbackChecks']))
    elif sys.argv[1:]==['--once',key]:
        evidence()
        once(key)
    else:
        raise SystemExit('Expected --once and the exact script hash')
