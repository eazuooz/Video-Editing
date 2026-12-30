"""Text-only preparation for 127. No media, worker, source lock or acceptance.

The frame bank follows score127.pose(cue, tick). Bind the requested cue's own
caption and camera to each image. Missing rows are [cue, tick], in first-use
order. No position or render time is inferred from the spoken word positions.
"""
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import re

import checks127
import depot127 as model
import guide127 as guide
import score127 as score

P = Path(__file__).resolve().parent
R = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/127'
W = D/'work/harbor127-f25a3392f1150747'
CLIP = '3MhcRPm7Zhg'
DRAFT = '376cd0fe5a795f4295b6caac3ef7d4c48e9270bbd8182257a6e2359ecd2fc9a2'
SWEEPS = {13:[13,0,31],14:[14,31,61],36:[36,0,31],37:[37,31,61]}


def need(test, why):
    if not test:
        raise ValueError(why)


def read(path, pin):
    path = R/path
    need(path.suffix in ('.json','.jsonl','.txt','.py'),'Text only')
    raw = path.read_bytes()
    need(sha256(raw).hexdigest()==pin,'Stale '+path.name)
    return raw.decode('utf-8-sig')


def load(path,pin):
    return json.loads(read(path,pin))


def documents():
    d = load(P/'drafts/127-lesson-v2.json',DRAFT)
    review = load(P/'trials/sibling-125-129-story-review-v1.json',d['storyReview'])
    row, = [r for r in review['rows'] if r['n']==127]
    fleet = load(P/'trials/126-127-fleet.json',d['fleet'])
    job, = [j for j in fleet['jobs'] if j['n']==127]
    start = load(Q/'start-field-a87625103a525031.json',
                 'da65d00e7bce192cad6edf09b7b5c19a0d4fac4806974bcc9e3decd8b57af123')
    need(start['job']==job and start['inputs']==d['fleet'] and job['count']==2
         and '127/'+job['proof']==d['gameSource']['frameLog'],'Window request')
    need(fleet['files'][d['base']]==d['baseSha256'] and fleet['files'][d['candidateFile']]==d['study']
         and row['inputsSha256']['projects/shorts-dev-catalog/trials/127-lead.json']==d['study'],
         'Base or study')
    base = load(P/d['base'],d['baseSha256'])
    lead = load(P/d['candidateFile'],d['study'])
    queue = load(P/'queue.json',review['queueSha'])
    excludes = load(P/'external-completions.json','06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef')
    need(review['queueSha']==lead['queueCheck']['queue']==excludes['queue']
         and [r['n'] for r in queue['entries'] if 'B81' in r['refs']]==[127]
         and all(r['n']!=127 for r in excludes['episodes'])
         and row['queueTopic']==lead['topic'] and lead['code']==row['code']=='B81','Scope')
    pins = {R/k:v for k,v in row['inputsSha256'].items()}
    other = P.parent/'shorts-dev-claude'
    plan,record,edit = other/'plans/127.json',other/'records/127.json',D.parents[1]/other.name/'v1/work/127/edit.json'
    other_plan = load(plan,pins[plan])
    other_edit = load(edit,pins[edit])
    need(d['siblingRecord']==pins[record] and load(record,pins[record])['planSha']==pins[plan]
         ==other_edit['planSha']==row['recordPlanSha'],'Sibling revision')
    pilot = load(Q/(W.name+'-check.json'),d['pilot']['proof'])
    need(pilot['inputs']['assets']==lead['hashes']['assets']
         and pilot['model']==lead['testDesign'] and pilot['inputs']['model']==lead['hashes']['model']
         and lead['hashes']['file']==d['gameSource']['recordedSha']
         and lead['hashes']['media']==d['gameSource']['evidence'],'Pilot inputs')
    for name in ('inspect_depot.py','scene_windows.py'):
        read(P/name,fleet['files'][name])
    need(pins[Q/'reference-survey.json']==d['reference']['survey']
         and pins[Q.parent/'reference/asr/B81.json']==d['reference']['transcript'],'Source survey')
    return d,base,pilot,lead,row,other_plan,other_edit


def reference(d,lead,row):
    ref = d['reference']
    study = lead['referenceStudy']
    proof = load(Q/'reference-survey.json',ref['survey'])['B81']
    text = load(Q.parent/'reference/asr/B81.json',ref['transcript'])
    words = [w['timestamp'] for w in text['words']]
    overlaps = [(i-1,i) for i in range(1,len(words)) if words[i][0]<words[i-1][1]]
    need(proof==study['sources'] and all(proof[k]==ref[k] for k in ('source','audio','transcript'))
         and ref['url']==row['source']==study['url'] and ref['source']==row['sourceRecord']['combinedSha']
         and ref['audio']==text['audio_sha256']==study['pcm'] and ref['samples24k']==study['samples']
         and ref['videoSeconds']==row['sourceVideoSeconds']==45.1 and ref['samples']==len(proof['times'])==64
         and lead['fullAudioReviewedByAssistant'] and not lead['continuousReferenceVideoReviewed']
         and not (ref['continuousPlayback'] or ref['newListening']) and len(words)==ref['words']==79
         and all(0<=a<b<=ref['videoSeconds'] for a,b in words)
         and overlaps==[(53,54)] and words[54][0]==29.24 and words[53][1]==29.6,'B81')
    used,cues = [],[]
    for b,prior in zip(ref['beats'],row['crosswalk'],strict=True):
        a,z = b['refWords0']
        i,j = b['cues']
        need([words[a][0],words[z][1]]==b['refSec']==prior['refVoiceSec']
             and b['catalogShots']==list(dict.fromkeys(s['shot'] for s in d['lines'][i-1:j]))
             and b['idea'],'Beat')
        used.extend(range(a,z+1))
        cues.extend(range(i,j+1))
    need(used==list(range(79)) and cues==list(range(1,68)) and len(d['refmap']['B81'])==8,'Coverage')


def lesson(d,base):
    need(d['n']==127 and d['code']=='B81' and d['localReviewOnly'] and d['status']=='draft'
         and not any(d[k] for k in ('scriptLocked','voiceTimed','pilotAccepted','approvedForNarration',
                    'publicUseConfirmed','humanApproved','finalCapture','videoComplete','uploaded')),'Draft only')
    need(all(base[k]==d[k] for k in ('policy','game','clip','docs','study','assetSelection'))
         and len(d['lines'])==67 and len(d['experiments'])==22
         and d['sweeps']=={str(i):v for i,v in SWEEPS.items()}
         and [i for c in d['controls'] for i in c['ids']]==list(range(1,68)),'Story')
    for k,name in [('title','제로 에이디'),('titleEn','0 A.D.')]:
        tags = re.findall(r'#\w+',d[k])
        need(name in d[k] and len(d[k])<=100 and len(tags)==len(set(tags))==5,k)
    anchors = {}
    for i,(l,b) in enumerate(zip(d['lines'],base['lines'],strict=True),1):
        shot = f'D{score.VIEWS[i]}' if i in score.VIEWS else 'G1' if i<3 else 'G2'
        need(l['id']==b['id']==i and l['shot']==b['shot']==shot and 0<len(l['en'].strip())<=36
             and l['ko'].strip(),f'Cue {i}')
        tokens = re.findall(r'\w+',l['ko'])
        words = anchors[i] = []
        for phrase in [l['spokenKo'],*d['extraWords'].get(str(i),[])]:
            t = phrase.split()
            hits = [j for j in range(len(tokens)) if tokens[j:j+len(t)]==t]
            need(t and len(hits)==1 and (not words or hits[0]>=words[-1]['end']),f'Whole phrase {i}')
            words.append(dict(words=phrase,begin=hits[0],end=hits[0]+len(t)))
    for j,(e,b) in enumerate(zip(d['experiments'],base['experiments'],strict=True),1):
        need(e['cues']==b['cues']==[i for i,v in score.VIEWS.items() if v==j]
             and e['shot']==f'D{j}' and e['engine']=='Unity' and e['project']=='unity/VideoEditing'
             and e['assets']==b['assets'] and 'Unity' in e['why'] and 'Unreal' in e['why']
             and all(e[k].strip() for k in ('question','change','result','needs')),f'D{j}')
    return anchors


def game(d,lead,row,other_plan,other_edit):
    src = d['gameSource']
    frames = load(Q.parent/src['frameLog'],src['frameLogSha'])
    clock = frames['clock']
    info = load(D/'game'/CLIP/'evidence.json',src['evidence'])
    sample = lead['sampledEvidence']
    overview = load(Q.parent/sample['path'],sample['sha256'])
    stream, = info['probe']['streams']
    need(frames['clip']==src['clip']==d['clip']==info['id']==lead['id']==CLIP
         and overview['source']==frames['source']==src['recordedSha']==info['sha256']
         and all(info[k]==src[k]==v for k,v in frames['credit'].items())
         and frames['evidence']==src['evidence'] and frames['draft']==d['baseSha256']
         and frames['manifest']==d['study'] and stream['avg_frame_rate']==src['fps']=='60/1'
         and [stream['width'],stream['height']]==src['resolution']==frames['dimensions']==[1920,1080]
         and stream['codec_type']=='video' and clock['timeBase']==src['timeBase']==[1,15360]
         and clock['packetCount']==10248 and clock['packetPts']==overview['original']==list(range(0,10248*256,256))
         and frames['decoded'] and frames['sourceRehashed'] and src['localReviewOnly']
         and not any(x['publicUseConfirmed'] for x in (src,info,frames))
         and not (frames['sourceAudio'] or src['sourceAudio'] or frames['selected'] or src['seen']
                  or src['continuousPlayback'] or frames['continuousPlayback'] or src['mediaRehashed']),'Source')
    prior, = [x for x in other_edit['shots'] if other_plan['shots'][x['shot']].get('src')==CLIP]
    first = round(60*other_plan['shots'][prior['shot']]['in'])
    stop = first+prior['b']-prior['a']
    old, = [s for s in row['sourceFootage'] if s['id']==CLIP]
    need(prior['shot']==src['avoid'][0]['shot']=='G3' and src['avoid'][0]['sourceF60']==[first,stop]==[1887,2062]
         and old['sha256']!=src['recordedSha'],'Sibling overlap')
    out = {}
    for name,lo,hi,target,trigger in [('G1',2068,2127,2088,2),('G2',3576,3969,3753,46)]:
        x = frames['shots'][name]
        g = d['gameCandidates'][name]
        w = src['sourceWindows'][name]
        a,b = w['nativeFrames']
        cues = [l['id'] for l in d['lines'] if l['shot']==name]
        mins = [(len(d['lines'][i-1]['en'])*60+17)//18 for i in cues]
        j = target-a
        need([a,b]==[x['firstFrame'],x['endExclusive']] and w['seconds']==[x['start'],x['end']]==[a/60,b/60]
             and w['pts']==[x['startPts'],x['stopPts']]==[256*a,256*b] and x['pts']==clock['packetPts'][a:b]
             and all(len(x[k])==b-a for k in ('fullFrameHashes','pixels')) and not x['adjacentEqualCrops']
             and not x['adjacentEqualFrames'] and x['viewport']==w['crop']
             and x['cues']==w['cueIds']==g['cues']==cues and g['window']==name and g['clip']==CLIP
             and not g['confirmed'] and g['range']==[lo,hi] and a<=lo<=target<hi<=b
             and lo>=stop+frames['guardFrames'] and g['target']==target and j in x['detailIndices']
             and g['trigger']==trigger and trigger in cues and sum(mins[:cues.index(trigger)])<=target-lo
             and sum(mins[cues.index(trigger):])<=hi-target
             and (name!='G1' or g['cover']==target),name)
        if name=='G1':
            delta = dict(x['fullLumaDelta96x54'])
            need(delta[hi-a-1]<3 and delta[hi-a]>6,'G1 change in whole-frame luma')
        out[name] = dict(candidate=name,sourceFrames=[lo,hi],sourcePts=[256*lo,256*hi],targetFrame=target,
                         targetPts=target*256,targetOutputIndex=target-lo,trigger=trigger,outputFrames=hi-lo,
                         minEnglishFramesByLine=mins,targetInDetail=True,targetCropSha=x['pixels'][j],
                         targetFullSha=x['fullFrameHashes'][j],confirmed=False)
    return out


def camera(row):
    """Centre X/Z, horizontal metres, elevation and dock in Scene127.Draw."""
    v,t = row['view'],row['tick']/60
    if v==2:
        t = t if row['id']==5 else 1
        return 40,25,99-5*t,65+25*t,True
    if v==15:
        return 2,2,10-3.2*t if row['id']==42 else 6.8,90,False
    if v in (4,5,13):
        return 40,25,95,90,True
    if v in (17,18):
        return 40,15,103,62,True
    if v in (1,22):
        return 40,25,96,57 if v==1 else 72,True
    x,z,w = {3:(41,25,18),6:(42,25,5.4),7:(0,0,24),8:(42,26,20.5),9:(5,2,23),
             10:(5,2,23),11:(2,2,31),12:(42,26,20.5),14:(0,0,24),16:(0,0,26),
             19:(0,0,108),20:(0,0,25),21:(0,0,25)}[v]
    return x,z,w,68 if v==16 else 78 if v in (20,21) else 90,False


def key(row):
    """Ignore the tick only when it cannot affect either draw or shader.
    The two histogram cases have different positions. The gate replay shares
    one camera. Only pilot-confirmed equal endpoint images are aliased.
    """
    i,t,v,c = (row[k] for k in ('id','tick','view','clock'))
    need(row==score.pose(i,t),'Invalid clock')
    if i in score.CLOCK:
        return ('clock',20 if v==21 else v,i==57,c)
    # Search uses the same progress sweep twice, once per narration line.
    i = {14:13,37:36}.get(i,i)
    if i in (6,7,9,11,15,18,20,21,23,25,26,27,28,29,33,34,35,40,43):
        t = 0
    joins = {(5,60):(6,0),(8,0):(7,0),(22,0):(21,0),(24,60):(25,0),
             (31,0):(30,0),(32,0):(31,60),(32,60):(31,60),(44,30):(43,0)}
    if i in (19,30,39,41) and t==60:
        t = 0
    return ('scene',*joins.get((i,t),(i,t)))


def native(d,pilot):
    cfg = pilot['inputs']
    meta = d['pilot']
    need(cfg==load(Q/(W.name+'-attempt.json'),meta['attempt'])
         and Path(pilot['capture'])==W and cfg['source']=='B81' and cfg['study']==d['study']
         and cfg['engine']['version']==meta['version'] and cfg['engine']['project']==meta['project']
         and cfg['plan']==d['baseSha256'] and cfg['support']['score127.py']==meta['score']
         and len(pilot['frames'])==len(pilot['checks'])==cfg['count']==meta['count']==218
         and pilot['trace']==meta['trace'] and pilot['phoneWidth']==375 and not pilot['flags']
         and not any(pilot[k] for k in ['visualReview','gameplayReviewed','humanApproved','finalCapture']),
         'Original trial')
    for name,pin in {'pilot127.py':cfg['driver'],'depot127.py':cfg['model'],**cfg['support']}.items():
        read(P/name,pin)
    for name,pin in cfg['unity'].items():
        read(P/(name+'.txt'),pin)
    prop,name,points,triangles,bounds = read(W/'geometry.txt',pilot['geometry']).strip().split(' | ')
    need(prop==read(W.with_suffix('.txt'),cfg['settings']).strip() and name=='Box_1'
         and 'unity/VideoEditing/'+prop in cfg['assets'] and int(points)==92 and int(triangles)==68 and bounds,
         'Dock model')
    poses = score.poses()
    saved = list(map(json.loads,read(W.with_suffix('.jsonl'),cfg['score']).splitlines()))
    trace = list(map(json.loads,read(W/'trace.jsonl',pilot['trace']).splitlines()))
    need(poses==saved and len(trace)==len(poses) and pilot['model']==model.report(),'Experiment settings')
    known,ids = {},{}
    for j,(s,r,report) in enumerate(zip(poses,trace,pilot['checks'],strict=True)):
        probe,flags = checks127.assess(s,j,r,pilot['model'])
        want = camera(s)
        need(not flags and all(isclose(r[k],expected,abs_tol=1e-5)
             for k,expected in zip(('cx','cz','span','elevation'),want[:4],strict=True))
             and r['dock']==want[4] and all(report[k]==v for k,v in probe.items())
             and report['contrast']>=5 and report['captions']=={lang:list(guide.titles(s,lang)) for lang in ('ko','en')},
             f'Camera or trace {j}')
        ids[s['id'],s['tick']] = j
        first = known.setdefault(key(s),j)
        pin = pilot['frames'][f'{j:05}.png']
        need(re.fullmatch('[a-f0-9]{64}',pin) and pin==pilot['frames'][f'{first:05}.png']
             and camera(poses[first])==camera(s),f'Raster mismatch {j}')
    flags = []
    need(checks127.comparisons(ids,trace,pilot['frames'],flags)==pilot['comparisons'] and not flags
         and [ids[k] for k in score.KEYS]==pilot['guideFrames'] and len(score.KEYS)==meta['guideFrames']==44,
         'Original comparison')
    return known


def coverage(known):
    bindings,missing,shots,by_cue = {},{},[],{}
    ranges = {cue:SWEEPS.get(cue,[cue,0,61]) for cue in score.VIEWS}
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
    return dict(fullTicks=sum(map(len,bindings.values())),pilotTicks=sum(k=='pilot' for r in bindings.values() for k,_ in r),
                fullStates=len(known)+len(missing),pilotStates=len(known),missingStates=len(missing),missingByCue=by_cue,
                nativeRanges=ranges,bindings=bindings,toFilm=shots)


def quantities(m):
    check = [x['decisions'] for x in m['simultaneous']]
    split = [x['decisions'] for x in m['staggered']]
    need(m['grid']==[40,25] and m['spacing']==2 and m['count']==1000 and m['center']==500 and m['radius']==4
         and m['candidates']==35 and len(m['hits'])==12 and m['allTests']==m['oneCell']==999000
         and m['localTests']==31712 and m['accepted']==11354 and m['fps']==60 and m['period']==6
         and check==[1000,0,0,0,0,0] and split==[167,167,167,167,166,166]
         and all(sum(x['distances'] for x in m[k])==31712 for k in ('simultaneous','staggered'))
         and m['emergency']==dict(lastQuery=0,event=1,nextQuery=6,lateByFrames=5)
         and not (m['includesGridBuild'] or m['measuredMilliseconds'] or m['gameInternals']),'Model')
    return dict(directed=[999000,31712],crowded=999000,selected=[35,12],totalMatches=11354,
                peaks=[max(check),max(split)],decisionSeries=[check,split],decisionTotals=[sum(check),sum(split)],
                simulationFrames=m['emergency'],millisecondsMeasured=False)


def plan():
    d,base,pilot,lead,row,other_plan,other_edit = documents()
    reference(d,lead,row)
    return dict(n=127,draft=DRAFT,pilot=d['pilot']['proof'],engine='Unity',
                wordRanges=lesson(d,base),game=game(d,lead,row,other_plan,other_edit),
                quantities=quantities(pilot['model']),approved=False,mediaRead=False,voiceTimed=False,
                localReviewOnly=True,holds=d['checks']+[g['limits'] for g in d['gameCandidates'].values()]+[
                    'Rehash media, native PNGs, asset and shader before reuse. Check public terms separately.',
                    'Match exact words and continuous motion. Keep raw pilot labels off until the correct reveal.'],
                **coverage(native(d,pilot)))


if __name__=='__main__':
    print(json.dumps({k:v for k,v in plan().items() if k not in ('bindings','toFilm','wordRanges','nativeRanges')},
                     indent=2,ensure_ascii=False))
