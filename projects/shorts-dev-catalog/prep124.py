"""Text-only audit for lesson 124. No worker imports, media opens, lock or acceptance.

nativeRanges[cue] = [native id, begin, end exclusive]. bindings[cue][local tick]
is ('pilot', serial) or ('missing', j) targeting score124.pose(*toFilm[j]).
Do not carry pilot captions into the new lesson.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

import sweep124 as model
import score124 as score

P = Path(__file__).resolve().parent
R = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/124'
W = D/'work/rail124-v2-0d9c5939118fe089'
CLIP = '8_5rN5jNrFw'
DRAFT = '3f167327df8a6b264f1f59ee02b068bc34246c0a0e02a4e733d64c0fedfac274'


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def read(path,pin):
    path = R/path
    need(path.suffix in ('.json','.jsonl','.txt','.csv','.py'),'Text only')
    raw = path.read_bytes()
    need(sha256(raw).hexdigest()==pin,'Stale '+path.name)
    return raw.decode('utf-8-sig')


def documents():
    d = json.loads(read(P/'drafts/124-lesson-v2.json',DRAFT))
    study = json.loads(read(P/'trials/sibling-121-124-story-review-v1.json',d['storyReview']))
    row, = [r for r in study['rows'] if r['n']==124]
    pins = {R/k:v for k,v in row['inputsSha256'].items()}
    files = {k:read(k,v) for k,v in pins.items()}
    def get(path):
        return json.loads(files[path])
    pilot = get(Q/(W.name+'-check.json'))
    lead = get(P/'trials/124-lead.json')
    base = get(P/d['base'])
    queue = json.loads(read(P/'queue.json',lead['queueCheck']['queue']))
    excluded = json.loads(read(P/'external-completions.json',
        '06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef'))
    sibling = P.parent/'shorts-dev-claude'
    need([r['n'] for r in queue['entries'] if 'B78' in r['refs']]==[124]
         and excluded['queue']==lead['queueCheck']['queue'] and all(r['n']!=124 for r in excluded['episodes'])
         and d['siblingRecord']==pins[sibling/'records/124.json']
         and get(sibling/'records/124.json')['planSha']==pins[sibling/'plans/124.json']
         and row['sibling']['source']['clip']!=CLIP,'Queue and sibling separation')
    ref = d['reference']
    transcript = get(Q.parent/'reference/asr/B78.json')
    words = [w['timestamp'] for w in transcript['words']]
    need(all(ref[k]==v for k,v in row['source'].items())
         and ref['proof']==lead['referenceStudy']['sources']==get(Q/'reference-survey.json')['B78']
         and ref['proof']['audio']==transcript['audio_sha256']==ref['referenceAudioHashInRecord']
         and ref['words']==len(words)==50 and all(a<b for a,b in words)
         and len(ref['beats'])==6,'B78 evidence')
    used,shots = [],[]
    for b,old in zip(ref['beats'],row['beats'],strict=True):
        a,z = b['refWords0']
        need(all(b[k]==old[k] for k in ('refWords0','refSec','idea','catalogShots'))
             and [words[a][0],words[z][1]]==b['refSec'],'Beat')
        used.extend(range(a,z+1))
        shots.extend(b['catalogShots'])
    need(used==list(range(46)) and list(dict.fromkeys(shots))==
         list(dict.fromkeys(l['shot'] for l in d['lines'])),'Reference coverage')
    need(pilot['inputs']['study']==base['study']==pins[P/'trials/124-lead.json']
         and lead['testDesign']==model.report() and pins[P/d['base']]==d['baseSha256']
         and lead['hashes']['assets'].items()<=pilot['inputs']['assets'].items()
         and pins[Q.parent/d['pilot']['checkFile']]==d['pilot']['proof']
         and pins[Q.parent/d['gameSource']['frameLog']]==d['gameSource']['frameLogSha'],'Pilot pins')
    return d,base,pilot,get


def lesson(d,base):
    need(d['n']==124 and d['code']=='B78' and d['status']=='draft' and d['localReviewOnly']
         and not any(d[k] for k in ('voiceTimed','scriptLocked','pilotAccepted','approvedForNarration',
                'publicUseConfirmed','finalCapture','humanApproved','videoComplete','uploaded')),'Draft only')
    for k,title in [('title','스트리트 파이터 6'),('titleEn','Street Fighter 6')]:
        need(title in d[k] and len(d[k])<=100 and len(re.findall(r'#\w+',d[k]))==5,k)
    need(len(d['lines'])==60 and len(base['experiments'])==17
         and d['extraWords']=={'38':['반 장'],'39':['예순 장이면']},'Lesson size')
    anchors = {}
    for i,l in enumerate(d['lines'],1):
        shot = 'D'+str(score.VIEWS[i]) if i in score.VIEWS else 'G1' if i<=3 else 'G2'
        need(l['id']==i and 0<len(l['en'].strip())<=36 and l['shot']==shot,f'Cue {i}')
        tokens = re.findall(r'\w+',l['ko'])
        ends = anchors[i] = []
        for phrase in [*d['extraWords'].get(str(i),[]),l['spokenKo']]:
            t = phrase.split()
            hits = [j for j in range(len(tokens)) if tokens[j:j+len(t)]==t]
            need(len(hits)==1 and (not ends or hits[0]>=ends[-1]['end']),f'Whole phrase {i}')
            ends.append(dict(begin=hits[0],end=hits[0]+len(t),words=phrase))
    for j,e in enumerate(base['experiments'],1):
        need(e['shot']==f'D{j}' and e['cues']==[i for i,v in score.VIEWS.items() if v==j]
             and e['project']=='unity/VideoEditing' and e['engine']=='Unity'
             and 'Unity' in e['why'] and 'Unreal' in e['why'],f'D{j}')
    return anchors


def game(d,get):
    src = d['gameSource']
    f = get(Q.parent/src['frameLog'])
    video = get(D/'game'/CLIP/'evidence.json')
    clock = f['clock']
    stream, = video['probe']['streams']
    need(src['clip']==d['clip']==f['clip']==video['id']==CLIP
         and src['recordedSha']==video['sha256']==f['source'] and src['evidence']==f['evidence']
          and all(video[k]==v and (k=='title' or src[k]==v) for k,v in f['credit'].items())
         and stream['codec_type']=='video' and stream['avg_frame_rate']==src['fps']=='60000/1001'
         and [stream['width'],stream['height']]==src['resolution']==f['dimensions']==[1920,1080]
         and src['timeBase']==clock['timeBase']==[1,60000] and clock['packetCount']==14701
         and clock['packetPts']==list(range(0,14701*1001,1001)) and f['decoded'] and f['sourceRehashed']
         and not any(x['publicUseConfirmed'] for x in (src,video,f))
         and not (src['sourceAudio'] or f['sourceAudio'] or src['continuousPlayback'] or f['selected'])
         and set(src['sourceWindows'])==set(f['shots'])=={'G1a','G1b','G2a','G2b'},'Game source')
    for name,x in f['shots'].items():
        spec = src['sourceWindows'][name]
        a,b = spec['nativeFrames']
        need([a,b]==[x['firstFrame'],x['endExclusive']] and spec['cueIds']==x['cues']
             and spec['seconds']==[round(i*1001/60000,6) for i in (a,b)]
             and all(0<=n*1001/60000-x[k]<1001/60000 for n,k in ((a,'start'),(b,'end')))
             and spec['pts']==[x['startPts'],x['stopPts']]==[1001*a,1001*b]
             and x['pts']==clock['packetPts'][a:b] and x['viewport']==spec['crop']==[420,0,1080,1080]
             and all(len(x[k])==b-a for k in ('fullFrameHashes','pixels'))
             and not (x['adjacentEqualCrops'] or x['adjacentEqualFrames'])
             and all(b*1001/60000<=r['start'] or a*1001/60000>=r['end'] for r in f['excluded']),name)
    out = {}
    for shot,name,a,b,target,cues,trigger in [('G1','G1a',2605,2805,2674,[1,2,3],2),
                                             ('G2','G2b',6225,6435,6249,[28,29],28)]:
        g = d['gameCandidates'][shot]
        x = f['shots'][name]
        j = target-x['firstFrame']
        mins = [(len(d['lines'][i-1]['en'])*60+17)//18 for i in cues]
        need(g['window']==name and not g['confirmed'] and g['range']==[a,b] and g['target']==target
             and x['firstFrame']<=a<=target<b<=x['endExclusive'] and g['trigger']==trigger
             and g['cues']==cues==[l['id'] for l in d['lines'] if l['shot']==shot]
             and (shot!='G2' or g['cover']==target) and sum(mins)<=b-a,shot)
        out[shot] = dict(candidate=name,sourceFrames=[a,b],sourcePts=[a*1001,b*1001],targetFrame=target,
                         targetOutputIndex=target-a,trigger=trigger,outputFrames=b-a,confirmed=False,
                         minEnglishFramesByLine=mins,targetInDetail=j in x['detailIndices'],
                         targetCropSha=x['pixels'][j],targetFullSha=x['fullFrameHashes'][j])
    return out

def key(s):
    return tuple(s[k] for k in ('view','timeMilli','xMilli','speed','mode','trial'))+(s['id'] in (50,59),s['id']==60)


def native(d,pilot):
    cfg = pilot['inputs']
    need(cfg==json.loads(read(Q/(W.name+'-attempt.json'),pilot['attempt']))
         and cfg['entry']=='Yamyam124.Rail124.RunV2' and Path(pilot['capture'])==W
         and cfg['plan']==d['baseSha256'] and not pilot['flags'] and pilot['sampledOnly']
         and cfg['count']==len(pilot['frames'])==263 and not pilot['finalCapture'],'Pilot')
    for name,k in [('score124.py','timeline'),('guide124.py','guide'),('sweep124.py','model')]:
        read(P/name,cfg[k])
    for name,pin in cfg['unity'].items():
        read(P/(name+'.txt'),pin)
    logs = {k:read(W/k,v) for k,v in pilot['native'].items()}
    rows = map(json.loads,read(W.with_suffix('.jsonl'),cfg['score']).splitlines())
    traces = map(json.loads,logs['trace.jsonl'].splitlines())
    known = {}
    for j,(s,row,r,check) in enumerate(zip(score.pilot(),rows,traces,pilot['checks'],strict=True)):
        want = score.expected(s)
        a = r['result']
        need(s==row and j==r['serial']==check['frame'] and a==check['measurements']
             and all(r[k]==s[k]==check[k] for k in ('id','view','tick'))
             and all(a[k]==want[k] for k in ('lamps','passCount','masks'))
             and all(abs(x-y)<.00002 for k in ('metrics','thin','visible','contact')
                     for x,y in zip(a[k],want[k],strict=True)),f'Pilot pose {j}')
        first = known.setdefault(key(s),j)
        need(pilot['frames'][f'{first:05}.png']==pilot['frames'][f'{j:05}.png'],'View collision')
    return known


def events(pilot):
    m = model.report()
    a,b = m['normal'],m['fast']
    need(a['visibleTicks']==list(range(11,19)) and a['sampledTicks']==list(range(12,18))
         and score.limits(a['contact'])==[12,18,0] and m['oneContactPerPass']
         and m['controls']['after']['visible']['enter']==18.5
         and m['controls']['after']['contact'] is None,'Switch')
    need([b[k] for k in ('sampledHits','thinHits','sweptHits')]==[5,0,10]
         and b['spacing']==1.6 and m['horizontalReach']==4,'Sweep')
    samples = pilot['checks'][232]['samples']
    need([sum(samples[i:i+10]) for i in (0,10,20)]==[5,0,10],'Columns')
    for j,i,t,millis,touch in ((122,37,60,14750,True),(130,38,45,14750,True),(131,38,46,14767,False)):
        s = score.pose(i,t)
        check = pilot['checks'][j]
        need((check['id'],check['tick'])==(i,t) and s['timeMilli']==millis and
             score.expected(s)['lamps'][0]==touch and check['measurements']['contact']==[14.25,14.75,1],
             'Boundary')
    return dict(active=[12,18],touch=[37,60],separated=[38,46],ms=.5/60*1000,
                sampled=[51,5],thin=0,swept=[52,10])

def coverage(ranges,known):
    bindings,missing,shots,by_cue = {},{},[],{}
    for cue,(i,a,b) in ranges.items():
        refs = bindings[cue] = []
        start = len(shots)
        for t in range(a,b):
            r = score.pose(i,t)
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
    d,base,pilot,get = documents()
    ranges = {i:[i,0,61] for i in score.VIEWS}
    return dict(n=124,draft=DRAFT,pilot=d['pilot']['proof'],engine='Unity',
                wordRanges=lesson(d,base),game=game(d,get),events=events(pilot),
                mediaRead=False,approved=False,voiceTimed=False,localReviewOnly=True,
                holds=['Separate line 0, sampled 5 and disk 10. Check original labels and colored columns.',
                       'Check 38 release and 39 elapsed time on speech, then both guides at 375px.',
                       'Verify game duration, rights, assets and PNGs before reuse. Preserve sibling 124.'],
                **coverage(ranges,native(d,pilot)))
