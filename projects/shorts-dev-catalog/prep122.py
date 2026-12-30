"""Text-only preflight for the revised railway lesson. No decoding or staging.

plan()['bindings'][cue][tick] -> ('pilot', PNG serial) or ('missing', j).
The future camera input for j is score122.pose(*toFilm[j]). Always annotate
for the requested cue/tick, not its representative. ticks are simulation
states, not speech timings. Only the catalog pilot can supply these states.
"""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import checks122
import score122 as score


P = Path(__file__).resolve().parent
R = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/122'
STEM = 'railway122-e068818a80937da5'
W = D/'work'/STEM
CLIP = 'MKi0sz3Nso4'
DRAFT = '616a2c7bc826651b116fc53767fa9d00ba04b0c9466011c47dfceb0370a924f1'


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, pin):
    path = R/path
    need(path.suffix in ('.json','.jsonl','.py','.txt'), 'Text only')
    data = path.read_bytes()
    need(sha256(data).hexdigest()==pin, 'Stale '+path.name)
    return data.decode('utf-8-sig')


def documents():
    d = json.loads(read(P/'drafts/122-revision-20261231.json',DRAFT))
    files = {R/k:read(k,v) for k,v in d['inputsSha256'].items()}
    def get(path):
        return json.loads(files[R/path])
    queue = get(P/'queue.json')
    lead = get(P/'trials/122-lead.json')
    skipped = json.loads(read(P/'external-completions.json',
                     '06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef'))
    need([r['n'] for r in queue['entries'] if 'B76' in r['refs']]==[122]
         and skipped['queue']==lead['queueCheck']['queue']
         and all(x['n']!=122 for x in skipped['episodes']),'Queue')
    study = get(d['sibling']['sourceFile'])
    row, = [x for x in study['rows'] if x['n']==122]
    for path,pin in row['inputsSha256'].items():
        if R/path in files:
            need(d['inputsSha256'][path]==pin,'Study drift')
        else:
            read(path,pin)
    ref = lead['referenceStudy']['sources']
    transcript = get(D/'review/reference/asr/B76.json')
    words = transcript['words']
    need(row['sibling']['source']['clip']==d['sibling']['clip']!=CLIP
         and get(Q/'reference-survey.json')['B76']==ref and ref['audio']==transcript['audio_sha256']
         and len(words)==d['reference']['words']==81 and len(d['refmap']['B76'])==7,'Source identity')
    shots = []
    for j,(part,beat) in enumerate(zip(d['reference']['coverage'],row['beats'],strict=True)):
        a,b = part['refWords0']
        need(j==part['refmapIndex'] and beat['refWords0']==[a,b]
             and [words[a]['timestamp'][0], words[b]['timestamp'][1]]==part['refVoiceSec']==beat['refSec']
             and part['catalogShots']==beat['catalogShots'],'Reference chronology')
        shots.extend(part['catalogShots'])
    # Overlap belongs to the reference, never a splice or a word anchor.
    need(shots==list(dict.fromkeys(x['shot'] for x in d['lines']))
         and [words[63]['timestamp'][0],words[62]['timestamp'][1]]==[26.58,26.7],'Reference mapping')
    evidence = d['pilot122']
    pilot = get(evidence['report'])
    guide = get(evidence['guideReview'])
    receipt = get(evidence['guideReceipt'])
    need(guide['pilot']==receipt['check']==d['inputsSha256'][evidence['report']]
         and guide['receipt']==d['inputsSha256'][evidence['guideReceipt']]
         and receipt['trace']==pilot['trace'] and receipt['pilotOnly']
         and receipt['orientation']=='Y within each half before any labels'
         and not evidence['trialForThisDraft'],'Guide scope')
    return d,pilot,get


def lesson(d,pilot):
    need(d['n']==122 and d['code']=='B76' and d['status']=='draft' and d['localReviewOnly']
         and not any(d[k] for k in ('scriptLocked','voiceTimed','selected','pilotAccepted',
                     'finalCapture','publicUseConfirmed','uploaded','humanApproved','videoComplete')),'Draft only')
    for k,term in [('title','트레인 시뮬레이터'),('titleEn','Train Simulator')]:
        need(term in d[k] and len(d[k])<=100 and len(re.findall(r'#\w+',d[k]))==5,k)
    need(len(d['lines'])==len(d['cueActions'])==68 and len(d['experiments'])==18,'Lesson size')
    for i,line in enumerate(d['lines'],1):
        shot = 'D'+str(score.VIEWS[i]) if i in score.VIEWS else 'G1' if i<=3 else 'G2'
        need(line['id']==i and line['shot']==shot and line['ko'].strip() and 0<len(line['en'].strip())<=36
             and d['cueActions'][str(i)]['action'].strip(),f'Cue {i}')
    for j,(e,span) in enumerate(zip(d['experiments'],d['pilot122']['viewRanges'],strict=True),1):
        a,b = span['trialFrames']
        ids = [i for i,v in score.VIEWS.items() if v==j]
        need(e['shot']==span['shot']=='D'+str(j) and e['cues']==ids
             and span['cueIds']==[ids[0],ids[-1]] and e['engine']=='Unity' and e['newTrialRequired']
             and e['project']=='unity/VideoEditing' and 'Unity' in e['why'] and 'Unreal' in e['why']
             and all(a<=k<b and pilot['checks'][k]['view']==j for k in e['priorEvidence']['pilotFrames']),
             f'Experiment D{j}')


def game(d,get):
    src = d['gameSource']
    field = get(src['field'])
    video = get(D/'game'/CLIP/'evidence.json')
    stream, = video['probe']['streams']
    clock = get(P/'trials/122-train-clock-v1.json')
    need(d['clip']==src['id']==video['id']==field['clip']==clock['clip']==CLIP
         and src['videoRecordSha']==video['sha256']==field['source']==clock['source']
         and src['fieldSha']==clock['field']==d['inputsSha256'][src['field']]
         and src['evidenceSha']==field['evidence']==clock['evidence']
         and field['credit']==clock['credit'] and all(video[k]==v for k,v in clock['credit'].items())
         and stream['codec_type']=='video' and stream['avg_frame_rate']==src['fps']=='30000/1001'
         and [stream['width'],stream['height']]==field['dimensions']==[1920,1080]
         and field['decoded'] and not field['sourceAudio'] and not clock['originalAudio']
         and src['localReviewOnly'] and not src['publicUseConfirmed'] and not video['publicUseConfirmed']
         and field['excluded']==clock['excluded']==src['excludedPriorClips'] and len(field['excluded'])==6,
         'Train recording')
    out = {}
    sync = d['syncProposal']
    for name,candidate,span in [('G1','G1b',[3249,3404]),('G2','G2a',[4442,4522])]:
        g = d['gameCandidates'][name]
        old = clock['windows'][candidate]
        shot = field['shots'][candidate]
        a,b = span
        first,last = g['local']
        pts = [j*1001 for j in range(a,b)]
        need(g['candidate']==candidate and g['clip']==CLIP and not g['confirmed']
             and g['sourceFrames']==old['frames']==[shot['firstFrame']+first,shot['firstFrame']+last]==span
             and g['timeBase']==field['clock']['timeBase']==[1,30000]
             and g['sourcePts']==old['pts']==[pts[0],b*1001]
             and pts==field['clock']['packetPts'][a:b]==shot['pts'][first:last]
             and g['viewport']==shot['viewport']==[420,0,1080,1080]
             and not shot['adjacentEqualFrames'] and not shot['adjacentEqualCrops']
             and g['cues']==old['cues']==[x['id'] for x in d['lines'] if x['shot']==name]
             and [x['cue'] for x in g['cueAnchors']]==g['cues'],name)
        for held in field['excluded']:
            need(held['n']==96 and ((b+6)*1001/30000<=held['start'] or (a-6)*1001/30000>=held['end']),
                 'Overlaps 096')
        # Round the presentation clock once per excerpt. No per-line resets.
        edges = [round(Fraction(j*1001,500)) for j in range(b-a+1)]
        minimum = [(len(d['lines'][i-1]['en'])*60+17)//18 for i in g['cues']]
        need(edges==list(range(0,2*(b-a)+1,2)) and sum(minimum)<=edges[-1]
             and edges[-1]==sync['durationCapFrames60'][name]==old['output']==g['outputFrames60'],
             'Cadence or English duration')
        out[name] = dict(candidate=candidate,sourceFrames=span,sourcePts=g['sourcePts'],
                         minEnglishFramesByLine=minimum,outputFrames=edges[-1],confirmed=False)
    shot = field['shots']['G2a']
    g2 = d['gameCandidates']['G2']
    first = g2['local'][0]
    shade = sync['shade']
    study = clock['shadeStudy']
    mark = min(study['points'],key=lambda x:x['track'])
    need(shade==dict(cue=55,word='그늘이',targetOutputIndex=94,allowRange=[88,108])
         and mark==study['darkest']==d['measurements']['shadeSample']
         and mark['local']==65 and mark['output']==2*(65-first)==94
         and mark['pts']==shot['pts'][65]==4493489 and mark['track']<20 and mark['upper']>100
         and study['sheet']==shot['sheet'],'Shadow sample')
    out['G2'].update(shadeFrame=shot['firstFrame']+65,shadePts=mark['pts'],targetOutputIndex=94,
                     allowedHalfOpen=[88,108])
    return out


def state(i,t):
    return score.expected(score.pose(i,t))


def anchor(i,text):
    """Zero-based whole words in the proposed script. No ASR or frame interpolation."""
    tokens = re.sub(r'[,?!。.]','',text).split()
    phrase = {11:'뒤처지죠',45:'십삼 미터에선',55:'그늘이',61:'여섯 채가',
              63:'나와',66:'두 채',68:'다음'}[i].split()
    def find(words):
        hits = [j for j in range(len(tokens)) if tokens[j:j+len(words)]==words]
        need(len(hits)==1,f'Whole phrase {i}')
        return hits[0]
    j = find(phrase)
    need(tokens.count(phrase[0])==(2 if i==66 else 1),f'Ambiguous cue {i}')
    if i==45:
        need(find(['십일','미터에선','남고'])+3==j and tokens[j+2:]==['꺼져요'],'11 before 13')
    if i==66:
        need(find(['두','박자'])<j,'Two beats before two houses')
    return dict(wordIndex=j,word=phrase[0],context=' '.join(phrase))


def events(d):
    ticks = {11:27,45:54,61:30,63:45,66:45,68:30}
    anchors = d['syncProposal']['anchors']
    need([(x['cue'],x['tick']) for x in anchors]==list(ticks.items()),'Event order')
    result = {}
    for x in [*anchors,d['syncProposal']['shade']]:
        i = x['cue']
        match = anchor(i,d['lines'][i-1]['ko'])
        need(match['word']==x['word'] and (i!=66 or x['context']==match['context']),f'Anchor {i}')
        result[i] = dict(match,tick=ticks.get(i))
    paths = {i:[state(i,t) for t in range(61)] for i in ticks}
    need([t for t,q in enumerate(paths[11]) if q['lateMs']>0]==list(range(14,28))
         and max(range(61),key=lambda t:paths[11][t]['lateMs'])==27,'Hitch')
    # The first number must finish on the first plateau, then show the return
    # to 11 m. The switch to 13 m is the start of the second number.
    need([q['front'] for q in paths[45]]==[-11]*6+[-9]*12+[-11]*12+[-9]*12+[-11]*12+[-13]*7
         and all(q['active'] and q['changes']==1 for q in paths[45][:54])
         and all(not q['active'] and q['changes']==2 for q in paths[45][54:]),'Release distance')
    result[45].update(holdFirstNumberThrough='십일 미터에선',firstTickRange=[0,6])
    for i in (61,63,66,68):
        before,after = paths[i][ticks[i]-1:ticks[i]+1]
        if i==66:
            need(before['completed']==1 and after['completed']==2 and not after['covered']
                 and not after['showNext'],'Two built before entry')
        else:
            need(before['covered'] and not before['showNext'] and not after['covered']
                 and after['completed']==(4 if i==63 else 6)
                 and after['missing']==(2 if i==63 else 0) and after['showNext']==(i!=63),
                 f'Exit {i}')
    return result


def quantities(d,pilot):
    r = d['measurements']
    need(pilot['model']==score.RUNS and r['budgetMs']==1000/60 and
         [r[k] for k in ('assumedBaseMs','assumedTreeMs','assumedMeshMs','lightFrameMs')]==[12,2,7,8],
         'Assumed costs')
    for k,expected in [('allAtOnce',[24]),('spread',[16]*3),('cold',[23,16,16]),('warm',[15,16,16,16])]:
        need([s['ms'] for s in score.RUNS[k]]==r[k]==expected,k)
    for j,lag in r['sampleLagMs']:
        need(round(pilot['checks'][j]['state']['lateMs'],1)==lag,'Pilot lag')
    need(list(score.model.DISTANCES)==r['distanceM'] and
         [state(i,60)['changes'] for i in (41,45)]==r['changes']==[6,2],'Thresholds')
    for name in ('created','reused'):
        need([state(i,60)[name] for i in (49,52)]==r[name],name)
    need(state(49,60)['created']==24 and state(52,60)['reused']==18 and state(53,60)['stored']==6
         and state(50,0)['ids']==state(52,60)['ids']==list(range(6)),'Visit accounting')
    for i,row in zip((61,63,68),r['passages'],strict=True):
        end = score.pose(i,60)
        q = score.expected(end)
        need(row==dict(speed=8//end['hidden'],early=end['early'],inside=end['hidden'],
                       ready=q['completed'],reveal=q['showNext']),'Passage')
    return dict(ms={k:r[k] for k in ('allAtOnce','spread','cold','warm')},
                earlyWithoutSpareMs=12+7,changes=r['changes'],passages=r['passages'])


def key(row):
    """State of both cameras including timing marks, tree serials and tunnel.
    Equal PNGs alone cannot establish that visits or counters agree.
    """
    q = score.expected(row)
    return row['view'],row['index'],row['id']>=57,json.dumps(q,sort_keys=True,allow_nan=False)


def native(d,pilot):
    cfg = pilot['inputs']
    evidence = d['pilot122']
    need(cfg==json.loads((Q/(STEM+'-attempt.json')).read_bytes()) and Path(pilot['capture'])==W
         and cfg['plan']==d['inputsSha256'][evidence['draft']] and cfg['source']=='B76'
         and cfg['unity']==evidence['unitySources'] and cfg['assets']==evidence['priorAssetRecords']
         and cfg['count']==len(pilot['frames'])==len(pilot['checks'])==168
         and not pilot['flags'] and not pilot['finalCapture'],'Pilot identity')
    read(W/'geometry.txt',pilot['geometry'])
    read(W.with_suffix('.txt'),cfg['settings'])
    rows = map(json.loads,read(W.with_suffix('.jsonl'),cfg['score']).splitlines())
    traces = list(map(json.loads,read(W/'trace.jsonl',pilot['trace']).splitlines()))
    need(len(traces)==336,'Missing panel')
    known = {}
    for j,(r,raw,saved) in enumerate(zip(score.pilot(),rows,pilot['checks'],strict=True)):
        measured,issues = checks122.assess(r,j,traces[2*j:2*j+2])
        need(raw==r and not issues and all(saved[k]==v for k,v in measured.items()),f'Pilot pose {j}')
        first = known.setdefault(key(r),j)
        pin = pilot['frames'][f'{j:05}.png']
        need(re.fullmatch('[a-f0-9]{64}',pin) and pin==pilot['frames'][f'{first:05}.png'],
             'Pilot state mismatch')
    return known


def coverage(known):
    bindings,missing,shots,by_cue = {},{},[],{}
    for i in score.VIEWS:
        refs = bindings[i] = []
        start = len(shots)
        for t in range(61):
            k = key(score.pose(i,t))
            if k in known:
                refs.append(('pilot',known[k]))
            else:
                if k not in missing:
                    missing[k] = len(shots)
                    shots.append([i,t])
                refs.append(('missing',missing[k]))
        if start<len(shots):
            by_cue[i] = len(shots)-start
    # D6 asks to finish placing the fourth and sixth trees on cues 23 and 24.
    # Keep all original states for auditing, but propose holding each previous
    # position until its line changes. This introduces no new native pose.
    limits = {22:30,23:30}
    for i,n in ((22,2),(23,4),(24,6)):
        need({state(i,t)['trees'] for t in range(limits.get(i,61))}=={n},'D6 timing')
    reused = sum(k=='pilot' for row in bindings.values() for k,j in row)
    return dict(fullTicks=61*len(bindings),pilotTicks=reused,fullStates=len(known)+len(missing),
                pilotStates=len(known),missingStates=len(missing),missingByCue=by_cue,
                bindings=bindings,toFilm=shots,proposedEndExclusive=limits)


def plan():
    d,pilot,get = documents()
    lesson(d,pilot)
    return dict(n=122,draft=DRAFT,pilot=d['inputsSha256'][d['pilot122']['report']],engine='Unity',
                game=game(d,get),events=events(d),quantities=quantities(d,pilot),
                mediaRead=False,approved=False,voiceTimed=False,localReviewOnly=True,
                holds=[
                    'Recheck pilot PNGs and assets before reuse. Check vertical orientation on each new camera.',
                    'Proposed D6 tick limits need a guide trial. Do not reveal later totals on cues 25 and 32.',
                    'Check spoken words for 11, 45, 55, 61, 63, 66 and 68. No inferred speech times.',
                    'Check continuous 310/160 game frames, controls, pointer, actual usage and rights.',
                    'Review both languages at 375px. Keep the exit triangle clear of the first house.'],
                **coverage(native(d,pilot)))


if __name__=='__main__':
    print(json.dumps({k:v for k,v in plan().items() if k not in ('bindings','toFilm')},
                     indent=2,ensure_ascii=False))
