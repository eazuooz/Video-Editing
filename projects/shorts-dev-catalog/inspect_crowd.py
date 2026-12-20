"""Contact sheets for episodes 124–126, with the original presentation clock."""
from fractions import Fraction
from pathlib import Path
import argparse

from series import P, D, Q, read, reserve, sha, store
from scene_windows import active, candidates, clock, digest, FLAGS, GUARD, inspect, require, stream, verify, window

MANIFEST = P/'trials/124-126-candidates-v1.json'
PIN = '69636453cfa747115b888994fd036443eca4c30201b1ae0fd8db65e9f3089581'
ANALYZER = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
NAMES = {124:'8_5rN5jNrFw',125:'uTkS3WUUzvs',126:'a9eExkaP04g'}


def prepare(n):
    require(__debug__ and n in NAMES and sha(MANIFEST)==PIN and sha(P/'scene_windows.py')==ANALYZER,
            'Check the reviewed metadata and measurement code')
    active(n)
    spec = read(MANIFEST)['episodes'][str(n)]
    clip = NAMES[n]
    draft,lead = P/f'drafts/{n}-pilot.json',P/f'trials/{n}-lead.json'
    meta = D/'game'/clip/'evidence.json'
    require(spec['clip']==clip and spec['draft']==sha(draft) and spec['study']==sha(lead)
            and spec['evidence']==sha(meta), 'Study changed')
    doc,study,video = read(draft),read(lead),read(meta)
    require(doc['study']==sha(lead) and doc['n']==study['n']==n and doc['status']=='draft'
            and not study['videoComplete'] and not study['publicUseConfirmed'], 'Draft conflict')
    channel, = video['probe']['streams']
    require(video['id']==study['id']==doc['clip']==clip and video['name']=='game.mp4'
            and video['sha256']==study['hashes']['file']==spec['file']
            and (channel['codec_type'],channel['width'],channel['height'])==('video',1920,1080)
            and all(video[k]==v for k,v in spec['credits'].items()), 'Source changed')
    require(all(sha(Q/name)==sig for name,sig in spec['sources'].items()), 'Earlier observation changed')
    old = []
    for f in sorted((P/'plans').glob('???.json')):
        if f.stem.isdigit():
            for key,v in read(f).get('gameShots',{}).items():
                if v.get('clip')==clip:
                    old.append(dict(n=int(f.stem),shot=key,start=v['start'],end=v['end']))
    if n==125:
        contact=P/'trials/106-contact-study.json'
        require(sha(contact)==study['companion'], 'Review the three reserved ARC Raiders passages again')
        reserved=[dict(n=106,shot=w['shot'],start=w['startPts']/1000,end=w['stopPts']/1000)
                  for w in read(contact)['studyWindows']]
        if (P/'plans/106.json').exists():
            require(old==reserved, 'Locked ARC Raiders cuts changed')
        else:
            require(not old, 'Unexpected use of ARC Raiders')
            old=reserved
    require(old==spec['avoid']==study['avoid'], 'Another use of the source needs review')
    requests = candidates(spec['windows'],old,doc)
    require(len(requests)==4, 'Check both alternatives')
    identity = dict(n=n,clip=clip,source=spec['file'],evidence=spec['evidence'],draft=spec['draft'],
                    manifest=PIN,method=sha(Path(__file__)),analyzer=ANALYZER,credit=spec['credits'],
                    excluded=old,guardFrames=GUARD,sourceAudio=False,dimensions=[1920,1080],**FLAGS)
    return identity,requests


def output(identity):
    return Q/str(identity['n'])/('field-'+digest(identity)[:16])/'frames.json'


def run(n,extract=False):
    identity,requests = prepare(n)
    path = output(identity)
    print(n,path,len(requests),flush=True)
    if not extract:
        return
    with reserve('inspect-'+str(n)):
        import av
        require(prepare(n)==(identity,requests), 'Study changed before analysis')
        file = D/'game'/identity['clip']/'game.mp4'
        require(file.resolve().is_relative_to(D.resolve()) and sha(file)==identity['source']
                and path.resolve().is_relative_to(Q.resolve()), 'Unrecognized game or report path')
        with av.open(str(file)) as media:
            track = stream(media)
            times = clock([p.pts for p in media.demux(track) if p.size],track.time_base,track.start_time)
        cuts = {k:window(v,times,identity['excluded']) for k,v in requests.items()}
        proof = dict(identity,clock=times,sourceRehashed=True,decoded=True,
                     units='Start inclusive, end exclusive, PTS in the source time base',
                     rgbHash='SHA256 of uncompressed RGB24 before JPEG',
                     duplicateIndex='Second of an identical pair relative to start')
        if not path.is_file():
            path.parent.mkdir(parents=True,exist_ok=False)
            with av.open(str(file)) as media:
                track = stream(media)
                require(track.time_base==Fraction(*times['timeBase']), 'Clock changed')
                track.thread_count = 2
                shots = {k:inspect(media,track,k,v,path.parent) for k,v in cuts.items()}
            require(prepare(n)==(identity,requests) and sha(file)==identity['source'], 'Inputs changed')
            store(path,dict(proof,shots=shots,shotsSha=digest(shots)))
        verify(path.parent,proof,cuts)
        print(n,sha(path),sum(len(c['pts']) for c in cuts.values()),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('number',type=int,choices=NAMES)
    cli.add_argument('--extract',action='store_true')
    args=cli.parse_args()
    run(args.number,args.extract)
