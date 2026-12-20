"""Match the two railway candidates to the 60 Hz edit. No lock, decoder or export."""
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image

import revision122 as lab
from series import D, P, read, sha

REVIEW = P/'trials/122-guide-review-v2.json'
FOOTAGE = D/'game/MKi0sz3Nso4'
PINS = {
    'trials/122-guide-review-v2.json':'d6e06d0eade429fd32da3625a900b969468bbeabaf76c80d2ddbb32d88eaff6c',
    'trials/122-native-sample-review-v1.json':'42e2f8d78111e837f782fada1dc91f4f8f71e8803dd25923d151b70985ea1305',
    'revision122.py':'bbac9034afed3caf9835c5f24a1d87de8090af58487c48b1dc7767436eaff911',
}
WINDOWS = {'G1b':(0,155),'G2a':(18,98)}
CUES = {'G1b':[1,2,3],'G2a':[54,55]}


def exposures(pts,stop,base):
    """Round absolute clip-relative boundaries once. Never round separately at cue cuts."""
    edges = [*pts,stop]
    if (not pts or not isinstance(base,Fraction) or base<=0
            or any(type(t)!=int for t in edges)
            or any(x>=y for x,y in zip(edges,edges[1:]))):
        raise ValueError('Missing or non-monotonic time')
    clock = [int((t-pts[0])*60*base+Fraction(1,2)) for t in edges]
    if any(b<=a for a,b in zip(clock,clock[1:])):
        raise ValueError('A source image would be lost at 60 Hz')
    return [i for i,(a,b) in enumerate(zip(clock,clock[1:])) for _ in range(b-a)]


def mapping(log,take):
    key = take['key']
    first,stop = WINDOWS[key]
    shot = log['shots'][key]
    t = shot['pts'][first:stop]
    last = shot['stopPts'] if stop==len(shot['pts']) else shot['pts'][stop]
    f = shot['firstFrame']+first
    end = shot['firstFrame']+stop
    if (shot['shot']!=key[:2] or shot['cues']!=CUES[key] or take['local']!=[first,stop]
            or take['frames']!=[f,end] or take['pts']!=[t[0],last] or take['n']!=len(t)
            or log['clock']['timeBase']!=[1,30000]
            or log['clock']['packetPts'][f:end+1]!=[*t,last]
            or [*t,last]!=[1001*i for i in range(f,end+1)]
            or shot['viewport']!=[420,0,1080,1080] or log['guardFrames']!=6
            or shot['adjacentEqualFrames'] or shot['adjacentEqualCrops']
            or len(set(shot['fullFrameHashes'][first:stop]))!=len(t)
            or len(set(shot['pixels'][first:stop]))!=len(t)):
        raise ValueError((key,'Wrong railway source or view'))
    for use in log['excluded']:
        if not ((end+6)*1001/30000<=use['start'] or (f-6)*1001/30000>=use['end']):
            raise ValueError(('Overlaps a prior episode',use['n']))
    order = exposures(t,last,Fraction(1,30000))
    if order!=[i for i in range(len(t)) for _ in range(2)]:
        raise ValueError('Check cadence and endpoint error')
    return [first+i for i in order]


def inventory():
    if not __debug__ or any(sha(P/k)!=h for k,h in PINS.items()):
        raise ValueError('Check railway sources')
    log = read(lab.FIELD)
    review = read(REVIEW)
    meta = FOOTAGE/'evidence.json'
    info = read(meta)
    shots = review['gameplayProposal']
    if (sha(lab.FIELD)!=review['gameFrames'] or review['gameFrames']!=lab.PINS[lab.FIELD]
            or shots!=read(lab.NATIVE)['gameplay']['recommended'] or log['n']!=122
            or [s['key'] for s in shots]!=list(WINDOWS) or log['sourceAudio'] is not False
            or not log['localReviewOnly'] or info['publicUseConfirmed'] or log['publicUseConfirmed']
            or log['dimensions']!=[1920,1080] or log['clip']!=info['id'] or info['id']!=FOOTAGE.name
            or sha(meta)!=log['evidence'] or info['sha256']!=log['source']
            or sha(FOOTAGE/'game.mp4')!=log['source']
            or any(info[k]!=v for k,v in log['credit'].items())
            or info['probe']['streams']!=[dict(codec_type='video',width=1920,height=1080,
                                               avg_frame_rate='30000/1001')]):
        raise ValueError('Recheck silent source, rights and time base')
    return log,shots


def panels():
    """Yield candidate indices and hashes. Never use study JPEGs as video."""
    log,shots = inventory()
    for take in shots:
        key = take['key']
        row = log['shots'][key]
        for n,index in enumerate(mapping(log,take)):
            yield dict(key=key,output=n,local=index,pts=row['pts'][index],
                       full=row['fullFrameHashes'][index],crop=row['pixels'][index])


def shade():
    """Measure the central track and the bright gap above it on the 112 px sheet."""
    log,shots = inventory()
    source = log['shots']['G2a']
    file = lab.FIELD.parent/source['review']
    if sha(file)!=source['sheet'] or file.name!='G2a-review.jpg':
        raise ValueError('Wrong contact page')
    order = mapping(log,shots[1])
    with Image.open(file) as pic:
        if pic.size!=(2016,1170):
            raise ValueError('Unexpected index layout')
        grid = np.asarray(pic.convert('L'))
    samples = []
    for j in order[::2]:
        y,x = (j//18)*130,(j%18)*112
        cell = grid[y:y+112,x:x+112]
        # Stop before the dashboard and exclude the bright pillars on the sides.
        track = round(float(cell[25:55,36:76].mean()),2)
        sky = round(float(cell[:12,39:73].mean()),2)
        samples.append(dict(local=j,output=order.index(j),pts=source['pts'][j],track=track,upper=sky))
    return samples


def report():
    log,shots = inventory()
    result = {}
    for take in shots:
        order = mapping(log,take)
        result[take['key']] = dict(cues=CUES[take['key']],frames=take['frames'],pts=take['pts'],
             source=len(set(order)),output=len(order),duration=take['duration'],
             endpointErrorMs=round((len(order)/60-take['duration'])*1000,6))
    samples = shade()
    darkest = min(samples,key=lambda r:r['track'])
    return dict(n=122,driver=sha(Path(__file__)),inputs=PINS,clip=log['clip'],source=log['source'],
        evidence=log['evidence'],credit=log['credit'],field=sha(lab.FIELD),excluded=log['excluded'],
        windows=result,shadeStudy=dict(sheet=log['shots']['G2a']['sheet'],darkest=darkest,
             units='local frame, first 60 Hz slot in G2, 1/30000 s, mean luma in two JPEG regions',
             points=[r for r in samples if r['local'] in (18,40,54,59,62,65,68,72,81,97)]),
        originalAudio=False,selected=False,continuousPlayback=False,voiceReviewed=False,
        localReviewOnly=True,approved=False,publicUseConfirmed=False,rendered=False)


if __name__=='__main__':
    data = report()
    print(data['windows'],data['shadeStudy']['darkest'])
