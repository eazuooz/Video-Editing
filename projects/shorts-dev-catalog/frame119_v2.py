"""Contact sheets for 119, with a single silent 1080p source, with the original presentation clock."""
from fractions import Fraction
from pathlib import Path
import argparse

from series import P, D, Q, read, reserve, sha, store
from scene_windows import active, candidates, clock, digest, FLAGS, GUARD, inspect, require, stream, verify, window

MANIFEST = P/'trials/119-windows-v2.json'
PIN = '4a090fe62e2b2a54775f7ea0eec8c0736bbaa8f870f68a253919961acf934978'
ANALYZER = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
NAMES = {119:'OMgQXnziN-U'}


def prepare(n):
    require(__debug__ and n in NAMES and sha(MANIFEST)==PIN and sha(P/'scene_windows.py')==ANALYZER,
            'Check the reviewed metadata and measurement code')
    active(n)
    spec = read(MANIFEST)
    clip = NAMES[n]
    draft,lead = P/f'drafts/{n}-pilot.json',P/f'trials/{n}-lead.json'
    meta = D/'game'/clip/'evidence.json'
    require(spec['clip']==clip and spec['draft']==sha(draft) and spec['study']==sha(lead)
            and spec['evidence']==sha(meta), 'Study changed')
    doc,study,video = read(draft),read(lead),read(meta)
    require(doc['study']==sha(lead) and doc['n']==study['n']==n and doc['status']=='draft'
            and not study['videoComplete'] and not study['publicUseConfirmed'], 'Draft conflict')
    review=P/'trials/119-framing-review-v1.json'
    require(sha(review)==spec['readback'] and sha(Q/spec['prior'])==spec['priorSHA256'],
            'Prior footage review changed')
    field=read(Q/spec['prior'])
    for label,samples,window_spec in zip(spec['originalRoles'],spec['localPTS'],spec['windows'],strict=True):
        row=field['shots'][label]
        require(row['viewport']==window_spec['viewport'] and all(
            idx in row['detailIndices'] and window_spec['start']<row['seconds'][idx]<window_spec['end']
            for idx in samples), 'Pilot observations must stay in view')
    for updated in spec['changes']:
        before=doc['lines'][updated['id']-1]
        require((before['id'],before['shot'])==(updated['id'],updated['shot']), 'Cue identity changed')
    survey_hash=field['source']
    channel, = video['probe']['streams']
    require(video['id']==study['id']==doc['clip']==clip and video['name']=='game.mp4'
            and video['sha256']==survey_hash==spec['file']
            and (channel['codec_type'],channel['width'],channel['height'])==('video',1920,1080)
            and all(video[k]==v for k,v in spec['credits'].items()), 'Source changed')
    old = []
    for f in sorted((P/'plans').glob('???.json')):
        if f.stem.isdigit():
            for key,v in read(f).get('gameShots',{}).items():
                if v.get('clip')==clip:
                    old.append(dict(n=int(f.stem),shot=key,start=v['start'],end=v['end']))
    require(old==spec['avoid'] and len(old)==12, 'Another use of the source needs review')
    requests = candidates(spec['windows'],old,doc)
    require(set(requests)=={'G1','G2'}, 'Check both roles')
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
