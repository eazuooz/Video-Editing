"""118. Read the four proposed ink windows. --once SHA queues one guarded inspection."""
from fractions import Fraction
from pathlib import Path
import sys
import time

import assembly103 as base
import run_remaining as queue
import scene_windows as field
from scene_windows import require
from series import D, O, P, Q, W, guard, read, reserve, sha, store

TRIAL = P/'trials/118-windows-v1.json'
PIN = '87d984a75ddea79df66b94f814d74c506d1b97b8fb088b4a9f444cb320ddbcb0'
ANALYZER = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
CLIP = 'XYCm3En92_E'
GAME = D/'game'/CLIP/'game.mp4'
WAIT = W/'inspect118-wait.json'
TASK = W/'inspect118-worker.json'
PRIORITY = ('teaching103','paired103','voice106','assembly106','corrections','observe-pair','grass116')


def prepare():
    field.active(118)
    require(__debug__ and sha(TRIAL)==PIN and sha(P/'scene_windows.py')==ANALYZER
            and 118 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(118),
            'Check episode ownership and inputs')
    spec = read(TRIAL)
    draft,lead,meta = P/'drafts/118-pilot.json',P/'trials/118-lead.json',GAME.with_name('evidence.json')
    require(spec['draft']==sha(draft) and spec['study']==sha(lead) and spec['evidence']==sha(meta)
            and all(sha(Q/file)==v for file,v in spec['sources'].items()),'Changed study')
    doc,study,video = map(read,(draft,lead,meta))
    track, = video['probe']['streams']
    require(doc['status']=='draft' and doc['study']==spec['study'] and doc['n']==study['n']==spec['n']==118
            and spec['clip']==video['id']==study['preferred']==doc['clip']==CLIP
            and video['sha256']==spec['file'] and video['name']==GAME.name
            and not video['publicUseConfirmed'] and all(video[k]==v for k,v in spec['credits'].items())
            and (track['codec_type'],track['width'],track['height'])==('video',1920,1080),'Source drift')
    require(not any(shot.get('clip')==CLIP for p in (P/'plans').glob('???.json')
                    for shot in read(p).get('gameShots',{}).values()),'Clip already used')
    windows = field.candidates(spec['windows'],[],doc)
    require([c['cues'] for c in windows.values()]==[[1,2],[1,2],[29,30],[29,30]],'New narration cues')
    identity = dict(n=118,clip=CLIP,source=spec['file'],evidence=spec['evidence'],draft=spec['draft'],
                    manifest=PIN,method=sha(Path(__file__)),analyzer=ANALYZER,credit=spec['credits'],
                    excluded=[],guardFrames=field.GUARD,sourceAudio=False,dimensions=[1920,1080],**field.FLAGS)
    folder = Q/'118'/('field-'+field.digest(identity)[:16])
    return folder,identity,windows


def cuts_for(windows,timing):
    require(Fraction(*timing['timeBase'])==Fraction(1,12800),'Changed presentation clock')
    known = set(timing['packetPts'])
    require(all(set(row['contextPts'])<=known for row in windows.values()),'Missing survey frame')
    return {key:field.window(item,timing,[]) for key,item in windows.items()}


def extract(expected):
    with reserve('ink-window-118'):
        import av
        folder,identity,windows = expected
        require(prepare()==expected and not folder.exists() and sha(GAME)==identity['source']
                and GAME.resolve().is_relative_to(D.resolve()) and folder.resolve().is_relative_to(Q.resolve()),
                'Source or destination changed')
        with av.open(str(GAME)) as media:
            track = field.stream(media)
            times = field.clock([p.pts for p in media.demux(track) if p.size],track.time_base,track.start_time)
        cuts = cuts_for(windows,times)
        proof = dict(identity,clock=times,decoded=True,sourceRehashed=True,units='start <= PTS * timeBase < end')
        folder.mkdir(exist_ok=False)
        with av.open(str(GAME)) as media:
            track = field.stream(media)
            require(track.time_base==Fraction(*times['timeBase']),'Decode clock changed')
            track.thread_count = 2
            shots = {k:field.inspect(media,track,k,cut,folder) for k,cut in cuts.items()}
        require(prepare()==expected and sha(GAME)==identity['source'],'Inputs changed')
        store(folder/'frames.json',dict(proof,shots=shots,shotsSha=field.digest(shots)))
        field.verify(folder,proof,cuts)
        print(folder,sha(folder/'frames.json'),flush=True)


def once(key):
    expected = prepare()
    require(key==expected[1]['method'] and not expected[0].exists(),'Check existing attempt')
    g = guard()
    wait = g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while base.permitted(g) and sha(Path(__file__))==key:
            if not any((W/(name+'-wait.json')).exists() for name in PRIORITY) and base.clear(g):
                task = g.SingleWorker(path=TASK)
                task.acquire()
                try:
                    if (not g.LEASE.exists() and not any(p!=TASK for p in W.glob('*worker.json'))
                            and not g.busy_reason() and base.permitted(g)):
                        extract(expected)
                        return
                finally:
                    task.close()
            time.sleep(29)
    finally:
        wait.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        folder,identity,windows = prepare()
        print(folder,folder.exists(),identity['method'],list(windows))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit(__doc__)
