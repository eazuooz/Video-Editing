"""Text-only #125 preflight. No media, processes, locks or approval.

plan()['bindings'][cue][local_tick] is ('pilot', serial) or ('missing', j).
score125.pose(*toFilm[j]) describes the latter. nativeRanges maps each demo
cue to [native ID, first tick, end exclusive]. Pilot reuse is CONDITIONAL:
this compares both camera records, not the PNGs or downstream labels.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

import checks125
import gait125
import score125 as score


P = Path(__file__).resolve().parent
R = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/125'
W = D/'work/walker125-1de3998f9d81ca9e'
CLIP = 'uTkS3WUUzvs'
DRAFT = '4757fbd8aa3314ed2446900498fc3ca2537900e4068e724b11b4ad73526ce779'
SLICES = {3:[4,0,3],4:[4,3,61],34:[35,0,5],35:[35,5,61]}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, pin):
    p = R/path
    need(p.suffix in ('.json','.jsonl','.txt','.py'), 'Text inputs only')
    raw = p.read_bytes()
    need(sha256(raw).hexdigest()==pin, 'Stale '+p.name)
    return raw.decode('utf-8-sig')


def documents():
    d = json.loads(read(P/'drafts/125-lesson-v2.json',DRAFT))
    story = json.loads(read(P/'trials/sibling-125-129-story-review-v1.json',d['storyReview']))
    cuts = json.loads(read(P/'trials/125-128-cut-alternatives-v1.json',d['cutReview']))
    row, = [r for r in story['rows'] if r['n']==125]
    alt, = [r for r in cuts['rows'] if r['n']==125]
    # Both broader studies cite other projects and media. Only load relevant text.
    pins = {R/k:v for k,v in row['inputsSha256'].items()}
    for k,v in cuts['inputsSha256'].items():
        need(pins.setdefault(R/k,v)==v, 'Evidence disagreement '+k)

    def get(p):
        return json.loads(read(p,pins[p]))

    base = get(P/d['base'])
    lead = get(P/'trials/125-lead.json')
    sibling = P.parent/'shorts-dev-claude'
    queue = json.loads(read(P/'queue.json',lead['queueCheck']['queue']))
    excluded = json.loads(read(P/'external-completions.json',
        '06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef'))
    need([r['n'] for r in queue['entries'] if 'B79' in r['refs']]==[125]
         and excluded['queue']==lead['queueCheck']['queue']
         and all(r['n']!=125 for r in excluded['episodes'])
         and pins[P/'trials/sibling-125-129-story-review-v1.json']==d['storyReview']
         and pins[sibling/'records/125.json']==d['siblingRecord']
         and get(sibling/'records/125.json')['planSha']==pins[sibling/'plans/125.json']
         and row['recordPlanSha']==pins[sibling/'plans/125.json'], 'Queue and sibling')
    ref = d['reference']
    transcript = get(Q.parent/'reference/asr/B79.json')
    source = lead['referenceStudy']
    proof = ref['proof']
    need(d['baseSha256']==pins[P/d['base']] and base['study']==pins[P/'trials/125-lead.json']
         and d['game']==row['gameKo']==base['game'] and d['clip']==base['clip']==CLIP
         and ref['docs']==base['docs']==lead['sources']
         and row['sourceSurveyMatch'] and ref['url']==source['url']==row['source']
         and ref['videoSeconds']==row['sourceVideoSeconds']
         and ref['audioSeconds']==row['sourceAudioSeconds']
         and proof==source['sources']==get(Q/'reference-survey.json')['B79']
         and proof['audio']==transcript['audio_sha256']
         and proof['source']==row['sourceRecord']['combinedSha']
         and proof['transcript']==pins[Q.parent/'reference/asr/B79.json']
         and len(proof['times'])==source['sheetFrames']==64, 'Reference')
    words = transcript['words']
    need(len(words)==ref['words']==row['sourceASRWords']==63
         and [words[j]['text'].strip(' ,') for j in (8,43)]==['퍼즐을','여군동학']
         and all('포즈' in s and '역운동학' in s for s in (ref['notes'],source['notes'][-1])),
         'Check prior ASR corrections')
    reference(ref,words,row['crosswalk'],d['lines'])
    return d,base,lead,alt,get


def reference(ref, words, crosswalk, lines):
    spans = [w['timestamp'] for w in words]
    need(all(0<=a<b<=ref['audioSeconds'] and (not i or spans[i-1][1]<=a)
             for i,(a,b) in enumerate(spans)), 'Nonpositive or overlapping source words')
    used,cues = [],[]
    for b,old in zip(ref['beats'],crosswalk,strict=True):
        a,z = b['refWords0']
        i,j = b['cues']
        need(b['refSec']==old['refVoiceSec']==[spans[a][0],spans[z][1]]
             and b['catalogShots']==list(dict.fromkeys(l['shot'] for l in lines[i-1:j])), 'Beat')
        used.extend(range(a,z+1))
        cues.extend(range(i,j+1))
    need(used==list(range(63)) and cues==list(range(1,63)), 'Coverage or story order')


def lesson(d, base):
    need(d['n']==125 and d['code']=='B79' and d['status']=='draft' and d['localReviewOnly']
         and not any(d[k] for k in ('voiceTimed','scriptLocked','pilotAccepted','approvedForNarration',
              'publicUseConfirmed','finalCapture','humanApproved','videoComplete','uploaded')), 'Draft only')
    for name,game in [('title','아크 레이더스'),('titleEn','ARC Raiders')]:
        need(game in d[name] and len(d[name])<=100 and len(re.findall(r'#\w+',d[name]))==5, name)
    need(len(d['lines'])==62 and len(d['controls'])==len(base['experiments'])==17
         and d['extraWords']=={'30':['오른쪽 가운데'],'32':['다른 세 발이'],
                                '45':['오십의'],'59':['닿네요']}, 'Cue structure')
    ranges,anchors = {},{}
    for i,line in enumerate(d['lines'],1):
        need(i==line['id'] and 0<len(line['en'].strip())<=36
             and line.get('nativeRange')==SLICES.get(i), f'Cue {i}')
        if i in (1,2,33):
            shot = 'G2' if i==33 else 'G1'
        else:
            native,a,b = ranges[i] = line.get('nativeRange',[i,0,61])
            shot = 'D'+str(score.VIEWS[native])
        need(line['shot']==shot, f'Shot {i}')
        tokens = re.findall(r'\w+',line['ko'])
        hints = anchors[i] = []
        for phrase in [line['spokenKo'],*d['extraWords'].get(str(i),[])]:
            t = phrase.split()
            hits = [j for j in range(len(tokens)) if tokens[j:j+len(t)]==t]
            need(t and len(hits)==1 and (not hints or hits[0]>=hints[-1]['end']), f'Whole phrase {i}')
            hints.append(dict(begin=hits[0],end=hits[0]+len(t),words=phrase))
    need([(n,t) for n,a,b in ranges.values() for t in range(a,b)]==
         [(n,t) for n in score.VIEWS for t in range(61)], 'Native order')
    for v,(x,y) in enumerate(zip(base['experiments'],d['controls'],strict=True),1):
        native = [i for i,z in score.VIEWS.items() if z==v]
        r = score.pose(native[0],0)
        need(x['shot']==y['shot']==f'D{v}' and x['cues']==native and x['project']=='unity/VideoEditing'
             and y['cues']==[i for i,(n,a,b) in ranges.items() if n in native]
             and score.kind(r,0)=='robot' and y['lowerView']==score.kind(r,1)
             and x['engine']==y['engine']=='Unity' and x['why']==y['why']
             and 'Unity' in x['why'] and 'Unreal' in x['why'], f'Experiment {v}')
    return ranges,anchors


def game(d, lead, alt, get):
    src = d['gameSource']
    f = get(Q.parent/src['frameLog'])
    video = get(D/'game'/CLIP/'evidence.json')
    read(Q.parent/src['frameLog'],src['frameLogSha'])
    read(D/'game'/CLIP/'evidence.json',src['evidence'])
    stream, = video['probe']['streams']
    clock = f['clock']
    pts = clock['packetPts']
    need(src['clip']==f['clip']==video['id']==alt['source']['clip']==CLIP
         and src['recordedSha']==f['source']==video['sha256']==lead['hashes']['file']==alt['source']['sha256']
         and src['evidence']==f['evidence']==lead['hashes']['media']
         and f['draft']==d['baseSha256'] and f['excluded']==lead['avoid']
         and {r['n'] for r in f['excluded']}=={106} and f['guardFrames']==src['guardFrames']==6
         and all(src[k]==video[k]==v for k,v in f['credit'].items())
         and stream['codec_type']=='video' and stream['avg_frame_rate']==src['fps']=='15854000/264449'
         and [stream['width'],stream['height']]==src['resolution']==f['dimensions']==[1920,1080]
         and src['timeBase']==clock['timeBase']==[1,1000] and len(pts)==clock['packetCount']==15854
         and Counter(b-a for a,b in zip(pts,pts[1:]))=={16:5020,17:10833}
         and f['sourceRehashed'] and f['decoded'] and f['localReviewOnly'] and src['localReviewOnly']
         and not any(x['publicUseConfirmed'] for x in (src,video,f))
         and not (src['sourceAudio'] or f['sourceAudio'] or src['continuousPlayback'] or f['selected']),
         'Game identity and clock')
    proposed, = [a for a in alt['alternatives'] if a['candidate']=='primary']
    cuts = proposed['cuts']
    out = {}
    last = 0
    for shot, ids, targets, original in [('G1',[1,2],[1778,1948,3746],cuts[:3]),
                                         ('G2',[33],[5509],cuts[3:])]:
        g = d['gameCandidates'][shot]
        need(not g['confirmed'] and g['cues']==ids==[l['id'] for l in d['lines'] if l['shot']==shot]
             and (shot!='G1' or g['cover']==1948 and g['stamp']==['서로 다른 순간','Separate moments']),
             'Do not import sibling slots')
        selected = []
        for c,m,target in zip(g['cuts'],original,targets,strict=True):
            name = c['window']
            field = f['shots'][name]
            first = field['firstFrame']
            a,b = c['range']
            j,k = a-first,b-first
            need(name==m['field'] and [a,b]==m['sourceFrames'] and [j,k]==m['local']
                 and first<=a<=target<b<=field['endExclusive'] and a>=last
                 and c['pts']==[pts[a],pts[b]]==m['pts'] and field['pts'][j:k]==pts[a:b]
                 and c['target']==target and target in c['detailFrames']==[u+first for u in m['detailLocal']]
                 and set(m['detailLocal']).issubset(field['detailIndices'])
                 and src['crop']==field['viewport']==[420,0,1080,1080]
                 and all(pts[b+6]<=round(z['start']*1000) or pts[a-6]>=round(z['end']*1000)
                         for z in f['excluded']), f'Game cut {a}')
            for kind in ('pixels','fullFrameHashes'):
                pins = field[kind][j:k]
                need(len(pins)==b-a and all(re.fullmatch('[a-f0-9]{64}',s) for s in pins)
                     and all(x!=y for x,y in zip(pins,pins[1:])), f'Duplicate or missing {kind}')
            selected.append(dict(window=name,sourceFrames=[a,b],sourcePts=[pts[a],pts[b]],
                                 targetFrame=target,targetPts=pts[target],
                                 targetCropSha=field['pixels'][target-first],
                                 targetFullSha=field['fullFrameHashes'][target-first]))
            last = b
        mins = [(len(d['lines'][i-1]['en'])*60+17)//18 for i in ids]
        ms = sum(b-a for a,b in (c['sourcePts'] for c in selected))
        need(sum(mins)*1000<=60*ms, 'English cannot fit candidate windows')
        out[shot] = dict(candidates=selected,minEnglishFramesByLine=mins,
                         availableMs=ms,confirmed=False,voiceTimed=False)
    return out


def key(r):
    """The two panels depend on view, model time and pose switches, not wording."""
    return r['view'],r['clock'],r['shift'],r['low'],r['raised']


def native(d, base, lead):
    p = d['pilot']
    cfg = json.loads(read(Q/(W.name+'-attempt.json'),p['attempt']))
    need(p['name']==W.name and not (p['pixelsVerified'] or p['phoneReviewed'])
         and cfg['plan']==d['baseSha256'] and cfg['study']==base['study']
         and cfg['assets']==lead['hashes']['assets'] and cfg['source']=='B79'
         and not (cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
         and cfg['model']==lead['hashes']['model'] and gait125.report()==lead['testDesign']
         and W.name.endswith(sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()[:16]),
         'Native attempt')
    for name,pin in {'pilot125.py':cfg['driver'],'gait125.py':cfg['model'],**cfg['support']}.items():
        read(P/name,pin)
    for name,pin in cfg['unity'].items():
        read(P/(name+'.txt'),pin)
    settings = read(W.with_suffix('.txt'),cfg['settings']).strip()
    mesh = read(W/'geometry.txt',p['geometry']).strip().split(' | ')
    need(mesh[:4]==[settings,'Cone_1','241','128']
         and 'unity/VideoEditing/'+settings in cfg['assets']
         and read(W/'done.txt',p['done']).strip()=='6000.6.0f1 168', 'Geometry text')
    rows = list(map(json.loads,read(W.with_suffix('.jsonl'),cfg['score']).splitlines()))
    trace = list(map(json.loads,read(W/'trace.jsonl',p['trace']).splitlines()))
    need(rows==list(score.pilot()) and len(rows)==cfg['count']==p['count']==168
         and len(trace)==p['traceRows']==336, 'Native sample count')
    return audit(rows,trace)


def audit(rows,trace):
    known,ids,checks = {},{},[]
    need(len(rows)*2==len(trace), 'Simultaneous camera records')
    for j,r in enumerate(rows):
        pair = trace[2*j:2*j+2]
        data,flags = checks125.assess(r,j,pair)
        need(not flags, f'Pilot {j} {flags}')
        first = known.setdefault(key(r),j)
        # Repeated logical states must agree in both panel projections and visible IDs.
        if first!=j:
            need(all(data[k]==checks[first][k] for k in ('state','marks','visible')),
                 f'Different pilot telemetry {first}/{j}')
        checks.append(data)
        ids[r['id'],r['tick']] = j
    return known,checks125.comparisons(ids,checks)


def coverage(ranges,known):
    bindings,missing,shots,by_cue = {},{},[],{}
    for cue,(i,a,b) in ranges.items():
        refs = bindings[cue] = []
        start = len(shots)
        for t in range(a,b):
            k = key(score.pose(i,t))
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


def events():
    """Native positions and measured quantities, never inferred ASR times."""
    def state(i,t):
        return score.expected(score.pose(i,t))

    def lf(i,t):
        return state(i,t)['legs'][0]

    need([state(22,t)['lag'] for t in (29,30)]==[11.5,12]
         and lf(22,30)['phase']=='launch' and lf(22,30)['contact']
         and lf(26,3)['contact'] and not lf(26,4)['contact']
         and state(24,60)['goal'][0]-state(24,60)['ring'][0]==12
         and state(27,60)['body'][0]-state(26,0)['body'][0]==8
         and state(28,60)['lag']==-4, 'Foot target')
    need([x['name'] for x in state(31,30)['legs'] if not x['contact']]==['LF','RM','LR']
         and [state(32,t)['contacts'] for t in (0,19,21,22,40,60)]==[6,6,6,3,3,6]
         and state(32,20)['legs'][3]['phase']=='launch'
         and score.pose(62,60)['clock']==136 and state(62,60)['contacts']==6, 'Alternation')
    leg = lf(46,30)
    checks125.compare('triangle',[leg[k] for k in ('upper','lower','requested','angle')],[30,40,50,90])
    need(lf(48,30)['foot']==lf(49,30)['foot'] and lf(48,30)['knee'][1]<lf(49,30)['knee'][1],
         'Knee alternatives')
    need(lf(51,58)['foot']==[66,6,46] and lf(51,58)['gap']==-2
         and lf(53,53)['foot']==[48,20,46] and lf(54,45)['foot'][0]>66
         and lf(54,45)['gap']==12 and lf(55,53)['foot']==[72,8,46], 'Step height')
    need(lf(58,30)['requested']==80 and lf(58,30)['miss']==10
         and lf(59,44)['miss']>0 and lf(59,45)['miss']==0, 'Reach limit')
    return dict(signal=[22,30],firstAir=[26,4],three=[31,30],land=[32,0],
                nextSignal=[32,19],nextAir=[32,22],edge=[51,58],high=[53,53],
                crossing=[54,45],onStep=[55,53],reach=[59,45],allDown=[62,60])


def plan():
    d,base,lead,alt,get = documents()
    ranges,anchors = lesson(d,base)
    known,metrics = native(d,base,lead)
    return dict(n=125,draft=DRAFT,pilotAttempt=d['pilot']['attempt'],trace=d['pilot']['trace'],
                engine='Unity',game=game(d,lead,alt,get),events=events(),quantities=metrics,
                wordRanges=anchors,mediaRead=False,pilotAccepted=False,approved=False,voiceTimed=False,
                localReviewOnly=True,holds=[
                    'Preserve sibling 125. No authorization to bypass launch guards.',
                    'Recheck the native asset, PNG integrity, duplicate hashes, 375px guides and full captures.',
                    'Rehash and watch actual game crops. No ground contact claims. Public use unconfirmed.',
                    'Use native PTS. Shorten only within windows, never replay or borrow prior edit slots.',
                    'Await positive whole words, gate guide125 results and numbers, separate launch and lift.',
                    'Review both languages and the closing sampled motion. No narration or timing approval.'],
                **coverage(ranges,known))


if __name__=='__main__':
    print(json.dumps({k:v for k,v in plan().items() if k not in ('bindings','toFilm','wordRanges')},
                     ensure_ascii=False,indent=2))
