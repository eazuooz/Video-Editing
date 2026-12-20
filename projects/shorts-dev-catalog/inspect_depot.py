"""Inspect two real-time 0 A.D. passages. Reuse the original trailer packet log."""
import argparse
from pathlib import Path
from fractions import Fraction
from series import D, P, Q, read, reserve, sha, store
from scene_windows import active, candidates, clock, digest, FLAGS, GUARD, inspect, require, stream, verify, window

DRAFT = P/'drafts/127-pilot.json'
NOTES = P/'trials/127-lead.json'
DRAFT_PIN = 'f5d6c901479af131d28b82db3a20d9eb26c85e53e0cc7442f004bffe7469eb4e'
NOTE_PIN = '6856ba29202c55e161117a8c46ca92617c7ab206a3cb484c66932ae14128b2ff'
ANALYZER = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
LOG = Q/'097/overview-304a9c2427c99e1f/times.json'
VIDEO = D/'game/3MhcRPm7Zhg/game.mp4'


def prepare(n):
    require(__debug__ and n==127 and sha(DRAFT)==DRAFT_PIN and sha(NOTES)==NOTE_PIN,
            'Expected the reviewed depot draft')
    active(n)
    study,doc=read(NOTES),read(DRAFT)
    spec=study['sampledEvidence']
    require(sha(P/'scene_windows.py')==ANALYZER and sha(LOG)==spec['sha256']
            and all(sha(LOG.parent/name)==h for name,h in spec['pages'].items()), 'Overview changed')
    evidence=VIDEO.with_name('evidence.json')
    clip=read(evidence)
    require(sha(evidence)==study['hashes']['media'] and clip['sha256']==read(LOG)['source']
            and clip['sha256']==study['hashes']['file'] and study['id']==doc['clip']==clip['id']
            and doc['study']==NOTE_PIN and not study['publicUseConfirmed'], 'Unexpected original')
    require(not any(clip['id'] in f.read_text('utf8') for f in (P/'plans').glob('???.json')),
            'Check earlier cuts before using this footage')
    cuts=candidates(study['windows'],[],doc)
    record=dict(n=n,clip=clip['id'],source=clip['sha256'],evidence=sha(evidence),draft=DRAFT_PIN,
                manifest=NOTE_PIN,method=sha(Path(__file__)),analyzer=ANALYZER,
                credit={k:clip[k] for k in ('url','author','title','license')},
                excluded=[],guardFrames=GUARD,sourceAudio=False,dimensions=[1920,1080],**FLAGS)
    return record,cuts


def output(record):
    return Q/'127'/('field-'+digest(record)[:16])/'frames.json'


def run(n,extract=False):
    record,requests=prepare(n)
    path=output(record)
    print(n,path,len(requests),flush=True)
    if not extract:return
    with reserve('inspect-127'):
        import av
        require(prepare(n)==(record,requests) and sha(VIDEO)==record['source'], 'Study changed')
        with av.open(str(VIDEO)) as media:
            track=stream(media)
            times=clock([p.pts for p in media.demux(track) if p.size],track.time_base,track.start_time)
        original=read(LOG)
        require(times['packetPts']==original['original'] and times['timeBase']==[1,original['scale']],
                'Reference timing changed')
        cuts={k:window(v,times,[]) for k,v in requests.items()}
        proof=dict(record,clock=times,sourceRehashed=True,decoded=True,
                   units='Start inclusive, end exclusive, PTS in the source time base',
                   rgbHash='SHA256 of uncompressed RGB24 before JPEG',
                   duplicateIndex='Second of an identical pair relative to start')
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=False)
            with av.open(str(VIDEO)) as media:
                track=stream(media)
                require(track.time_base==Fraction(*times['timeBase']), 'Clock changed')
                track.thread_count=2
                shots={k:inspect(media,track,k,v,path.parent) for k,v in cuts.items()}
            require(prepare(n)==(record,requests) and sha(VIDEO)==record['source'], 'Inputs changed')
            store(path,dict(proof,shots=shots,shotsSha=digest(shots)))
        verify(path.parent,proof,cuts)
        print(n,sha(path),sum(len(c['pts']) for c in cuts.values()),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('number',type=int,choices=[127])
    cli.add_argument('--extract',action='store_true')
    args=cli.parse_args()
    run(args.number,args.extract)
