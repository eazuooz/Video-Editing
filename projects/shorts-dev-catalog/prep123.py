"""Text-only audit for lesson 123. No worker imports, media opens, lock or acceptance.

nativeRanges[cue] = [native id, begin, end exclusive]. bindings[cue][local tick]
is ('pilot', serial) or ('missing', j) targeting score123.scene(*toFilm[j]).
Use the editorial cue for labels, the native id and begin+local tick for the model.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

import checks123
import guide123
import passage123 as model
import score123 as score

P = Path(__file__).resolve().parent
R = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/123'
W = D/'work/passage123-dc284ab97585b162'
CLIP = 'F61QQwHRRrE'
DRAFT = 'fc0d3d99f5f447945f78214c4f052793d5f4226746356ebf135c26e66c096e27'
SLICES = {62:[64,0,20],63:[64,20,40],64:[64,40,60]}
need = checks123.check


def read(path,pin):
    path = R/path
    need(path.suffix in ('.json','.jsonl','.txt','.map','.py'),'Text only')
    raw = path.read_bytes()
    need(sha256(raw).hexdigest()==pin,'Stale '+path.name)
    return raw.decode('utf-8-sig')


def documents():
    d = json.loads(read(P/'drafts/123-lesson-v2.json',DRAFT))
    study = json.loads(read(P/'trials/sibling-121-124-story-review-v1.json',d['storyReview']))
    row, = [r for r in study['rows'] if r['n']==123]
    pins = {R/k:v for k,v in row['inputsSha256'].items()}
    files = {k:read(k,v) for k,v in pins.items()}
    def get(path):
        return json.loads(files[path])
    pilot = get(Q/(W.name+'-check.json'))
    lead = get(P/'trials/123-lead.json')
    base = get(P/d['base'])
    queue = json.loads(read(P/'queue.json',lead['queueCheck']['queue']))
    excluded = json.loads(read(P/'external-completions.json',
        '06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef'))
    sibling = P.parent/'shorts-dev-claude'
    need([r['n'] for r in queue['entries'] if 'B77' in r['refs']]==[123]
         and excluded['queue']==lead['queueCheck']['queue'] and all(r['n']!=123 for r in excluded['episodes'])
         and d['siblingRecord']==pins[sibling/'records/123.json']
         and get(sibling/'records/123.json')['planSha']==pins[sibling/'plans/123.json']
         and row['sibling']['source']['clip']!=CLIP,'Queue and sibling separation')
    ref = d['reference']
    transcript = get(Q.parent/'reference/asr/B77.json')
    words = [w['timestamp'] for w in transcript['words']]
    need(all(ref[k]==v for k,v in row['source'].items())
         and ref['proof']==lead['referenceStudy']['sources']==get(Q/'reference-survey.json')['B77']
         and ref['proof']['audio']==transcript['audio_sha256']==ref['referenceAudioHashInRecord']
         and ref['words']==len(words)==64 and [j for j,(a,b) in enumerate(words) if a>=b]==[62,63]
         and len(ref['beats'])==7 and words[57][0]==27.76,'B77 evidence')
    used,shots = [],[]
    for b,old in zip(ref['beats'],row['beats'],strict=True):
        a,z = b['refWords0']
        need(all(b[k]==old[k] for k in ('refWords0','refSec','idea','catalogShots'))
             and [words[a][0],words[z][1]]==b['refSec'],'Beat')
        used.extend(range(a,z+1))
        shots.extend(b['catalogShots'])
    need(used==list(range(57)) and list(dict.fromkeys(shots))==
         list(dict.fromkeys(l['shot'] for l in d['lines'])),'Reference coverage')
    review = get(P/'trials/123-native-sample-review-v1.json')
    need(d['pilot']['nativeReview']==pins[P/'trials/123-native-sample-review-v1.json']
         and review['check']==pins[Path(review['checkFile'])]==d['pilot']['proof']
         and review['observations']==d['pilot']['sheetObservations']
         and review['draft']==pins[P/d['base']]==d['baseSha256']
         and pilot['inputs']['study']==base['study']==pins[P/'trials/123-lead.json']
         and pilot['inputs']['assets']==lead['hashes']['assets']
         and lead['avoid']==get(Q.parent/d['gameSource']['frameLog'])['excluded'],'Original sample')
    return d,base,pilot,review,get


def lesson(d,base):
    need(d['n']==123 and d['code']=='B77' and d['status']=='draft' and d['localReviewOnly']
         and not any(d[k] for k in ('voiceTimed','scriptLocked','pilotAccepted','approvedForNarration',
                'publicUseConfirmed','finalCapture','humanApproved','videoComplete','uploaded')),'Draft only')
    for k,title in [('title','섀도우 택틱스'),('titleEn','Shadow Tactics')]:
        need(title in d[k] and len(d[k])<=100 and len(re.findall(r'#\w+',d[k]))==5,k)
    need(len(d['lines'])==68 and len(base['experiments'])==17
         and d['extraWords']=={'42':['사라지죠'],'59':['이백사십 도로']},'Lesson size')
    ranges,anchors = {},{}
    for i,l in enumerate(d['lines'],1):
        need(l['id']==i and 0<len(l['en'].strip())<=36 and l.get('nativeRange')==SLICES.get(i),f'Cue {i}')
        if i in score.VIEWS or i in SLICES:
            native,a,b = l.get('nativeRange',[i,0,60])
            # Cut at 20 and 40 without repeating either seam. Keep endpoint 60.
            ranges[i] = [native,a,b+int(b==60)]
            shot = 'D'+str(score.VIEWS[native])
        else:
            shot = 'G2' if i==61 else 'G1'
        need(shot==l['shot'],f'Shot {i}')
        tokens = re.findall(r'\w+',l['ko'])
        ends = anchors[i] = []
        for phrase in [l['spokenKo'],*d['extraWords'].get(str(i),[])]:
            t = phrase.split()
            hits = [j for j in range(len(tokens)) if tokens[j:j+len(t)]==t]
            need(len(hits)==1 and (not ends or hits[0]>=ends[-1]['end']),f'Whole phrase {i}')
            ends.append(dict(begin=hits[0],end=hits[0]+len(t),words=phrase))
    need([(n,t) for n,a,b in ranges.values() for t in range(a,b)]==
         [(n,t) for n in score.VIEWS for t in range(61)],'Native order')
    for j,e in enumerate(base['experiments'],1):
        need(e['shot']==f'D{j}' and e['cues']==[i for i,v in score.VIEWS.items() if v==j]
             and e['project']=='unity/VideoEditing' and e['engine']=='Unity'
             and 'Unity' in e['why'] and 'Unreal' in e['why'],f'D{j}')
    return ranges,anchors


def game(d,get):
    src = d['gameSource']
    f = get(Q.parent/src['frameLog'])
    read(Q.parent/src['frameLog'],src['frameLogSha'])
    video = get(D/'game'/CLIP/'evidence.json')
    clock = f['clock']
    stream, = video['probe']['streams']
    need(src['clip']==d['clip']==f['clip']==video['id']==CLIP
         and src['recordedSha']==video['sha256']==f['source'] and src['evidence']==f['evidence']
         and all(src[k]==video[k]==v for k,v in f['credit'].items())
         and stream['codec_type']=='video' and stream['avg_frame_rate']==src['fps']=='60/1'
         and [stream['width'],stream['height']]==src['resolution']==f['dimensions']==[1920,1080]
         and src['timeBase']==clock['timeBase']==[1,15360] and clock['packetCount']==31172
         and clock['packetPts']==list(range(0,31172*256,256)) and f['decoded'] and f['sourceRehashed']
         and not any(x['publicUseConfirmed'] for x in (src,video,f))
         and src['localReviewOnly'] and f['localReviewOnly']
         and not (src['sourceAudio'] or f['sourceAudio'] or src['continuousPlayback'] or f['selected'])
         and set(src['sourceWindows'])==set(f['shots'])=={'G1a','G1b','G2a','G2b'},'Game source')
    for name,x in f['shots'].items():
        spec = src['sourceWindows'][name]
        a,b = spec['nativeFrames']
        need([a,b]==[x['firstFrame'],x['endExclusive']] and spec['cueIds']==x['cues']
             and spec['seconds']==[x['start'],x['end']]==[a/60,b/60]
             and spec['pts']==[x['startPts'],x['stopPts']]==[256*a,256*b]
             and x['pts']==clock['packetPts'][a:b] and x['viewport']==spec['crop']==[420,0,1080,1080]
             and all(len(x[k])==b-a for k in ('fullFrameHashes','pixels'))
             and not (x['adjacentEqualCrops'] or x['adjacentEqualFrames'])
             and all(b/60<=r['start'] or a/60>=r['end'] for r in f['excluded']),name)
    out = {}
    for shot,name,a,b,target,cues,trigger in [('G1','G1b',24284,24618,24469,[1,2,3,4],3),
                                             ('G2','G2a',8893,9032,8916,[61],61)]:
        g = d['gameCandidates'][shot]
        x = f['shots'][name]
        j = target-x['firstFrame']
        mins = [(len(d['lines'][i-1]['en'])*60+17)//18 for i in cues]
        need(g['window']==name and not g['confirmed'] and g['range']==[a,b] and g['target']==target
             and x['firstFrame']<=a<=target<b<=x['endExclusive'] and g['trigger']==trigger
             and g['cues']==cues==[l['id'] for l in d['lines'] if l['shot']==shot]
             and (shot!='G1' or g['cover']==target) and sum(mins)<=b-a,shot)
        out[shot] = dict(candidate=name,sourceFrames=[a,b],sourcePts=[a*256,b*256],targetFrame=target,
                         targetPts=target*256,targetOutputIndex=target-a,trigger=trigger,outputFrames=b-a,confirmed=False,
                         minEnglishFramesByLine=mins,targetInDetail=j in x['detailIndices'],
                         targetCropSha=x['pixels'][j],targetFullSha=x['fullFrameHashes'][j])
    return out

def quantities():
    s = score.scene
    rows = model.report()
    grid,point,safe = rows['grid'],rows['point'],rows['robot']
    measure = {k:model.metrics(path) for k,path in score.ROUTES.items()}
    need(len(grid['tiles'])==92 and len(point['rects'])==5 and len(grid['lookedAt'])==65
         and len(point['lookedAt'])==5 and score.COST[1]==(1,15)
         and [(s(i,60)['g'],s(i,60)['h']) for i in (10,11)]==[(1,15)]*2
         and [s(i,60)['seen'] for i in (12,13,28,29)]==[18,65,65,5]
         and [s(i,60)['reveal'] for i in (9,23)]==[92,5],'A* vs representation')
    need([round(measure[k]['metres'],2) for k in ('grid','middle','point','safe')]==[22,20.64,15.71,17.64]
         and [round(measure[k]['angle'],2) for k in ('grid','safe')]==[450,239.63]
         and (rows['radiusCm'],point['minCm'],safe['minCm'])==(30,0,40)
         and [h-l for m in (point,safe) for x,l,h in m['gates']]==[30]*4+[22]*4,'Robot geometry')
    return dict(tiles=92,rooms=5,examined=[65,5],firstStep=[1,15],radiusCm=30,
                minCentreCm=40,bodyClearanceCm=10,routes=measure)


def events():
    s = score.scene
    need([s(42,t)['state'] for t in (9,10,11)]==['open','touch','closed']
         and [round(10*s(i,t)['gap'],1) for i,t in ((38,60),(40,30),(41,60),(42,9),(42,10))]==
         [300,148.3,20,2,0] and s(44,0)['state']=='pivot','Funnel')
    need([round(10*(s(i,t)['distance']-3),2) for i,t in ((46,59),(46,60),(47,0),(47,1),(48,60),
           (54,60),(55,60))]==[2,0,0,-.5,-30,10,10]
         and [sum(f['kind']=='gauge' for f in s(i,60)['items']) for i in (49,50)]==[1,2]
         and [s(51,t)['margin'] for t in (0,30,60)]==[0,2,4],'Body clearance')
    last = next(t for t in range(61) if sum(o['kind']=='turn' and o['tint']==score.MINT
                for o in s(59,t)['items'])==4)
    drive = [s(68,t) for t in range(61)]
    stops = [t for t,r in enumerate(drive) if r['speed']==r['rate']==0]
    need(last==53 and s(67,59)['speed']>0 and s(67,60)['speed']==0
         and s(67,60)['clock']==drive[0]['clock']==430 and drive[1]['rate']<0
         and drive[5]['speed']>0 and [drive[t]['clock'] for t in stops]==
         [p['end'] for p in score.PHASES] and (drive[-1]['x'],drive[-1]['z'])==model.END,'Drive')
    return dict(aperture=[42,9,10,11],contact=[46,60],overlap=[47,1],fourTurns=[59,last],
                firstStop=[67,60],pivot=[68,1],restart=[68,5],stationaryTicks68=stops)


def key(s):
    """Both cameras and logical state. A hidden brush angle has no effect.
    Gallery123.Cone branches by cue 36–39 and 43–44, and uses the tick at 43–44.
    """
    i = s['id']
    row = dict(s,spin=s['spin'] if s['brush'] else 0,
               id=i if 36<=i<=44 else 0,tick=s['tick'] if i in (43,44) else 0)
    return sha256(json.dumps(row,allow_nan=False,separators=(',',':')).encode()).digest()


def native(d,pilot,review):
    cfg = pilot['inputs']
    need(cfg==json.loads(read(Q/(W.name+'-attempt.json'),review['attempt']))
         and cfg['timeline']==d['pilot']['score'] and cfg['source']=='B77'
         and cfg['plan']==d['baseSha256'] and Path(pilot['capture'])==W
         and cfg['count']==len(pilot['frames'])==len(pilot['checks'])==236
         and pilot['trace']==review['hashesVerified']['trace']
         and pilot['sampledOnly'] and not pilot['flags'] and not pilot['finalCapture'],'Pilot')
    for file,pin in {'score123.py':cfg['timeline'],'passage123.py':cfg['model'],
                     'pilot123.py':cfg['driver'],**cfg['support']}.items():
        read(P/file,pin)
    for k,pin in cfg['unity'].items():
        read(P/(k+'.txt'),pin)
    need(json.loads(read(W.with_suffix('.map'),cfg['routeMap']))==score.fixture()
         and read(W.with_suffix('.txt'),cfg['settings']).strip()==pilot['sourceGeometry']['path']
         and json.loads(read(W/'mesh.json',pilot['mesh']))==pilot['sourceGeometry']
         and checks123.metrics(json.loads(read(W/'metrics.json',pilot['measured'])))==pilot['metrics'],
         'Pilot measurements')
    rows = map(json.loads,read(W.with_suffix('.jsonl'),cfg['score']).splitlines())
    traces = list(map(json.loads,read(W/'trace.jsonl',pilot['trace']).splitlines()))
    need(len(traces)==472,'Camera pair')
    known = {}
    for j,(r,raw,saved) in enumerate(zip(score.pilot(),rows,pilot['checks'],strict=True)):
        panels = [checks123.measure(j,r,b,traces[2*j+b]) for b in (0,1)]
        need(raw==r and saved['frame']==j and all(saved[k]==r[k] for k in ('view','id','tick','clock','route'))
             and saved['panels']==json.loads(json.dumps(panels)) and list(guide123.labels(r))==saved['labels']
             and saved['pixels'],f'Pose {j}')
        first = known.setdefault(key(r),j)
        pin = pilot['frames'][f'{j:05}.png']
        need(re.fullmatch('[0-9a-f]{64}',pin) and pin==pilot['frames'][f'{first:05}.png'],'Native mismatch')
    return known


def coverage(ranges,known):
    bindings,missing,shots,by_cue = {},{},[],{}
    for cue,(i,a,b) in ranges.items():
        refs = bindings[cue] = []
        start = len(shots)
        for t in range(a,b):
            r = score.scene(i,t)
            checks123.audit(r)
            k = key(r)
            if k in known:
                refs.append(('pilot',known[k]))
            else:
                if k not in missing:
                    missing[k] = len(shots)
                    shots.append([i,t])
                refs.append(('missing',missing[k]))
        if len(shots)>start:
            by_cue[cue] = len(shots)-start
    reused = sum(k=='pilot' for row in bindings.values() for k,j in row)
    return dict(fullTicks=sum(map(len,bindings.values())),pilotTicks=reused,fullStates=len(known)+len(missing),
                pilotStates=len(known),missingStates=len(missing),missingByCue=by_cue,
                nativeRanges=ranges,bindings=bindings,toFilm=shots)


def plan():
    d,base,pilot,review,get = documents()
    ranges,anchors = lesson(d,base)
    return dict(n=123,draft=DRAFT,pilot=d['pilot']['proof'],engine='Unity',game=game(d,get),
                events=events(),quantities=quantities(),wordRanges=anchors,mediaRead=False,
                approved=False,voiceTimed=False,localReviewOnly=True,holds=[
                    'Rehash native PNGs, asset, shader and silent game before use. Preserve sibling 123.',
                    'Check full crops, especially 8916 between detail samples. Public rights unconfirmed.',
                    'Retime labels to actual words. Keep estimate off 10, 10 cm off 49, result off 53–54.',
                    'Hold 42:10 until the single direction is visible. Reveal 42:11 on 사라지죠.',
                    'Wait for turn 4 and 이백사십 도로 before revealing the safe sum. Check both languages at 375px.',
                    'Use a model disclaimer on 62–63, not guide 64. Check stop 67 and pivot 68 at playback speed.'],
                **coverage(ranges,native(d,pilot,review)))


if __name__=='__main__':
    print(json.dumps({k:v for k,v in plan().items() if k not in ('bindings','toFilm','wordRanges')},
                     indent=2,ensure_ascii=False))
