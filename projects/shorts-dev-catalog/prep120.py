"""Text-only #120 preflight. plan() neither reads media nor selects any output.

bindings[cue][tick] references ('pilot', serial) or ('missing', index into toFilm).
Each [cue,tick] in toFilm needs BOTH score120.scene panels on one native image.
Keep the original cue and tick when drawing the final guide. Native geometry has
no text. Validate real pixels, screen labels and word clocks before any reuse.
"""
from ast import literal_eval, parse, Assign
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import checks120
import score120 as score
import tokens120 as model


P = Path(__file__).resolve().parent
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/120'
STEM = 'token120-8ed76d75caea7771'
W = D/'work'/STEM
CLIP = 'Qhiagc1pmUg'
DRAFT = '70caa566180c9ef3bc9584ccf5d5d6a25ee9baa6cc3297641d305376bd6d4172'


def need(test, what):
    if not test:
        raise ValueError(what)


def read(path, pin):
    need(path.suffix in ('.json','.jsonl','.txt','.py'), 'Text sources only')
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == pin, 'Stale '+path.name)
    return raw


def load(path, pin):
    return json.loads(read(path,pin))


def documents():
    d = load(P/'drafts/120-lesson-v3.json', DRAFT)
    old = load(P/d['baseLesson']['file'], d['baseLesson']['sha256'])
    trial = load(P/'trials/120-game-selection-v1.json', d['gameReview'])
    guide = load(P/'trials/120-guide-review-v2.json', trial['guide'])
    first = load(P/'trials/120-sample-review-v1.json', guide['previous'])
    load(P/'trials/120-pre-survey-review-v1.json', first['prior'])
    window = load(P/'trials/120-windows-v1.json', first['windows'])['episodes']['120']
    native = load(P/'trials/120-native-sample-review-v1.json', guide['reading'])
    for name, pin in native['sources'].items():
        read(P/name,pin)
    pilot = load(Q/(STEM+'-check.json'),trial['pilot'])
    cfg = load(Q/(STEM+'-attempt.json'),native['attempt'])
    need(pilot['inputs']==cfg and cfg['count']==232 and not pilot['flags']
         and pilot['sampledOnly'] and not pilot['finalCapture'], 'Native trial')
    need(cfg['plan']==d['priorPlan']==trial['draftSha']==guide['draft']
         and cfg['source']==d['code']=='B74','Pilot identity')
    lead = load(P/d['candidateFile'],d['study'])
    queue = load(P/'queue.json',lead['queue'])
    need([x['n'] for x in queue['entries'] if 'B74' in x['refs']]==[120], 'Scope')
    skipped = json.loads((P/'external-completions.json').read_bytes())
    need(skipped['queue']==lead['queue'] and 120 not in {x['n'] for x in skipped['episodes']},
         'Sibling exclusion')
    prior = load(P.parent/'shorts-dev-claude/plans/120.json',trial['previous'])
    need(prior['n']==120 and prior['title']['ko']!=d['title'], 'Preserve sibling')
    ref = lead['referenceStudy']
    need(load(Q/'reference-survey.json',ref['survey'])['B74']==ref['sources']
         and d['refmap']['B74']==ref['check'] and len(ref['check'])==8, 'Reference order')
    text = load(D/'review/reference/asr/B74.json',ref['sources']['transcript'])
    need(text['scene']=='B74' and text['audio_sha256']==ref['sources']['audio'], 'Transcript')
    # Parse only the text mapping. Importing the older guide would pull in production drivers.
    tree = parse(read(P/'revision120.py',guide['implementation']))
    changes, = [literal_eval(node.value) for node in tree.body if isinstance(node,Assign)
                and getattr(node.targets[0],'id','')=='CHANGES']
    original = load(P/'drafts/120-pilot.json',cfg['plan'])['lines']
    for row in first['changes']:
        original[row['id']-1].update(ko=row['ko'],en=row['en'])
    for i,(ko,en) in changes.items():
        original[i-1].update(ko=ko,en=en)
    need(original==old['lines'], 'Mismatch with revision120')
    return d,old,trial,window,pilot


def validate(d, old):
    need(d['version']==3 and d['status']=='draft' and d['localReviewOnly']
         and not any(d[k] for k in ('scriptLocked','approvedForNarration','publicUseConfirmed',
                                     'humanApproved')), 'Unapproved draft only')
    for field,game in (('title','테트리스 이펙트'),('titleEn','Tetris Effect')):
        title = d[field]
        need(game in title and len(title)<=100 and len(re.findall(r'#\w+',title))==5,field)
    need(len(d['lines'])==len(old['lines'])==68 and len(d['experiments'])==17,'Cue count')
    for j,e in enumerate(d['experiments'],1):
        need(e['shot']=='D'+str(j) and e['cues']==[i for i,v in score.VIEWS.items() if v==j]
             and e['engine']=='Unity' and 'Unity' in e['why'] and 'Unreal' in e['why'],f'D{j}')
    for i,(line,previous) in enumerate(zip(d['lines'],old['lines']),1):
        need(i==line['id']==previous['id'] and line['shot']==previous['shot'], f'Continuity {i}')
        need(0<len(line['en'].strip())<=36, f'English line {i}')
        text = ' '+re.sub('[.,?!]','',line['ko'])+' '
        cues = line.get('earlier',[])+[[line['spokenKo'],line.get('tick')]]+line.get('later',[])
        last, end = -1, -1
        for phrase,t in cues:
            word = ' '+phrase+' '
            need(phrase and text.count(word)==1 and text.index(word)>end,f'Whole words {i}')
            end = text.index(word)+len(word)-2
            if i in score.VIEWS:
                need(line['shot']=='D'+str(score.VIEWS[i]) and type(t) is int
                     and last<t<=line.get('endTick',60)<=60,f'Pose tick {i}')
                last = t
            else:
                need(t is None and line['shot'] in ('G1','G2'),f'Game clock {i}')
    a = d['lines'][38]
    need(a['endTick']==29 and d['lines'][39]['tick']==0, 'Keep third token hidden')
    b = d['lines'][53]
    need(b['tick']==12 and b['later']==[['십 퍼센트예요',24]],'Star before reset')


def run_probability(n,m):
    """Count strings excluding a first run at the tail, including both boundaries."""
    if type(n)!=int or type(m)!=int or n<0 or m<=0:
        raise ValueError('Draw dimensions')
    if m>n:
        return Fraction()
    safe = [7**k for k in range(m)] + [7**m-6**m]
    for k in range(m+1,n+1):
        safe.append(7*safe[k-1]-6**m*safe[k-m-1])
    return 1-Fraction(safe[-1],7**n)


def quantities(record):
    need(record==model.report(), 'Pilot numbers')
    probs = [run_probability(1000,m) for m in (31,30)]
    need(all(x==model.drought(1000,m) for x,m in zip(probs,(31,30))), 'Wait recurrence')
    need(model.between(*[score.PRIOR[j:j+7] for j in (0,7)])==0
         and model.between(*[score.EXTREME[j:j+7] for j in (0,7)])==12, 'Bag order')
    run = score.example()[458:491]
    need(run[0]==run[-1]==1 and 1 not in run[1:-1], 'Illustrative misses')
    # Expected waiting time via backward recursion, independent of tokens120.rising().
    attempts = Fraction()
    for chance in range(100,9,-9):
        attempts = 1 + Fraction(100-chance,100)*attempts
    frequency = 1/attempts
    fixed,reset = frequency**2,Fraction(1,100)
    crit = record['critical']
    need(crit['ladder']==list(range(10,101,9)) and float(100*frequency)==crit['meanPercent']
         and float(fixed*100)==crit['independentPairPct'] and float(reset*100)==crit['conditionalPairPct']
         and float(reset/fixed)==crit['tripleRateRatio'], 'Rate or conditioning')
    return dict(oneWindowPct=float(100*Fraction(6,7)**31), any31Pct=float(100*probs[0]),
                any30Pct=float(100*probs[1]), starts=970, illustrativeDrawsInclusive=[460,490],
                waitOthers=12, nextBarBy=13, repeatWithReplacement='1/7',
                triesPerSuccess=float(attempts), ratePct=float(frequency*100),
                fixedPairAfterHitPct=float(fixed*100), risingPairAfterHitPct=1,
                risingToFixedRatio=float(reset/fixed))


def game(d,trial):
    field = load(Q/'field-c846b85203613b08/frames.json',trial['frames'])
    receipt = load(D/'game'/CLIP/'evidence.json',trial['evidence'])
    clock = field['clock']
    need(field['clip']==d['clip']==receipt['id']==CLIP and not field['sourceAudio']
         and receipt['sha256']==field['source']==trial['source']
         and field['dimensions']==[1920,1080] and field['evidence']==trial['evidence']
         and clock['timeBase']==[1,1000] and field['decoded'], 'Game identity')
    result = {}
    need(trial['credit']['url']=='https://www.youtube.com/watch?v='+CLIP
         and trial['credit']['author']=='Lazy 4k' and trial['localReviewOnly']
         and not trial['publicUseConfirmed'] and not trial['sourceAudio'], 'Credit and scope')
    for name,events in [('G1',[0,42,69,80,93,120,241,281]),('G2',[0,72,109,218,291,364])]:
        spec = d['gameCandidates'][name]
        slot = trial['slots'][name]
        row = field['shots'][spec['window']]
        a,b = spec['startFrame'],spec['endExclusive']
        need(all(spec[k]==v for k,v in slot.items()) and spec['clip']==CLIP
             and spec['viewport']==row['viewport']==[420,0,1080,1080]
             and [a,b]==[row['firstFrame'],row['endExclusive']]
             and row['pts']==clock['packetPts'][a:b] and not spec['confirmed']
             and not row['adjacentEqualFrames'] and not row['adjacentEqualCrops']
             and row['pts'][spec['anchor']]==spec['anchorMs'], 'Game slot '+name)
        lines = [x for x in d['lines'] if x['shot']==name]
        marked, = [x for x in lines if 'gameAnchor' in x]
        anchor = marked['gameAnchor']
        need(anchor==spec['anchor'] and spec['span']==[0,b-a]
             and [x['id'] for x in lines]==spec['cues'], 'Anchor '+name)
        # A lower bound based only on 18 English characters/s and 60 Hz.
        # Neither a voice duration nor a proposed cut.
        minimum = [(60*len(x['en'])+17)//18 for x in lines]
        need(sum(minimum)<=b-a and sum(minimum[:lines.index(marked)])<=anchor,
             'Too little room for the English captions '+name)
        result[name] = dict(candidate=[a,b], anchorFrame=a+anchor, anchorPtsMs=spec['anchorMs'],
                            minEnglishFramesByLine=minimum,
                            maxFramesBeforeAnchor=anchor, marksFrameAndPtsMs=[[a+j,row['pts'][j]] for j in events],
                            confirmed=False)
    return result


def pose_key(pair):
    """The cameras are fixed. Keep even the face-down identities in both views."""
    # m is a float in the Unity input, although stationary values can be
    # expressed by score120 as both 0 and 0.0. Do not round moving geometry.
    panels = [[dict(o,m=float(o['m'])) for o in s['items']] for s in pair]
    return sha256(json.dumps(panels,separators=(',',':'),allow_nan=False).encode()).digest()


def trace_rows(path,pin):
    for row in read(path,pin).decode('utf-8-sig').splitlines():
        yield json.loads(row)


def pilot_map(pilot):
    read(W/'mesh.json',pilot['mesh'])
    scores = trace_rows(W.with_suffix('.jsonl'),pilot['inputs']['score'])
    lenses = trace_rows(W/'trace.jsonl',pilot['trace'])
    kinds = ('token','pointer','pin','bend','ruler','bead','miss','success','query')
    margins = {k:[1080]*4 for k in kinds}
    numeral = 1080
    known = {}
    need(len(pilot['frames'])==len(pilot['checks'])==pilot['inputs']['count'],'Pilot count')
    for j,((i,t),entry) in enumerate(zip(score.pilot(),pilot['checks'],strict=True)):
        need((j,i,t,score.VIEWS[i])==tuple(entry[k] for k in ('frame','id','tick','view')),
             'Wrong pilot cue')
        pair = [score.scene(i,t,panel) for panel in (0,1)]
        for panel,s in enumerate(pair):
            lens = next(lenses,None)
            need(next(scores,None)==s and lens, 'Missing or stale panel')
            result = checks120.measure(j,s,lens)
            saved = entry['panels'][panel]
            need(not saved['pixels']['inspect'] and saved==dict(result,pixels=saved['pixels']),
                 'Trace and recorded result disagree')
            if result['glyphHeight375']:
                numeral = min(numeral,result['glyphHeight375'])
            for draw in lens['draws']:
                k = draw['kind']
                if k not in margins:
                    continue
                left,bottom = checks120.project(panel,checks120.vec(draw['low']))
                right,top = checks120.project(panel,checks120.vec(draw['high']))
                gaps = left,1080-right,top-27,513-bottom
                margins[k] = [min(a,b) for a,b in zip(margins[k],gaps)]
        first = known.setdefault(pose_key(pair),j)
        pin = pilot['frames'][f'{j:05}.png']
        need(re.fullmatch('[0-9a-f]{64}',pin) and pin==pilot['frames'][f'{first:05}.png'],
             'Ambiguous pilot image')
    need(not list(scores) and not list(lenses),'Surplus panels')
    need(0<numeral<1080 and all(0<m<1080 for line in margins.values() for m in line),
         'Clipped or missing marker')
    def project_size(w):
        return {k:[round(a*375*w/1080**2,3) for a in line] for k,line in margins.items()}
    return known, dict(order=['left','right','top','bottom'], pilot375=project_size(1080),
                       projectedInset375=project_size(984), minUprightGlyph375=round(numeral,3),
                       projectedInsetGlyph375=round(numeral*984/1080,3))


def ranges(indices):
    out = []
    for j in indices:
        if out and out[-1][1]==j:
            out[-1][1]+=1
        else:
            out.append([j,j+1])
    return out


def coverage(d,known):
    missing,bindings,hidden,usage = {},{},{},{}
    for i in score.VIEWS:
        row = bindings[i] = []
        down = []
        for t in range(61):
            pair = [score.scene(i,t,j) for j in (0,1)]
            if any(o['kind']=='token' and o['tint']==score.DIM for o in pair[0]['items']):
                down.append(t)
            key = pose_key(pair)
            if key in known:
                ref = ('pilot',known[key])
            else:
                ref = ('missing',missing.setdefault(key,len(missing)))
            row.append(ref)
            if t<=d['lines'][i-1].get('endTick',60):
                usage.setdefault(ref,[i,t])
        if down:
            hidden[i] = ranges(down)
    # The pilot showed #39's answer too early. It stays in the exhaustive audit,
    # but it is not a usable shot after the question's endTick.
    to_film = [usage[('missing',j)] for j in range(len(missing))]
    actual = {i:row[:d['lines'][i-1].get('endTick',60)+1] for i,row in bindings.items()}
    return dict(fullTicks=sum(map(len,bindings.values())), usableTicks=sum(map(len,actual.values())),
                fullStates=len(known)+len(missing), usableStates=len(usage),
                pilotStates=len(known), reusablePilotStates=len(usage)-len(missing),
                missingStates=len(missing), bindings=actual, toFilm=to_film, dimHalfOpen=hidden)


def plan():
    d,old,trial,window,pilot = documents()
    validate(d,old)
    need(window['clip']==CLIP and window['draft']==d['priorPlan']
         and window['evidence']==trial['evidence'], 'Window study')
    known,geometry = pilot_map(pilot)
    coverage_map = coverage(d,known)
    sibling = P.parent/'shorts-dev-claude/records/120.json'
    return dict(n=120,draft=DRAFT,pilot=trial['pilot'], geometry=geometry,credit=trial['credit'],
                calculation=quantities(pilot['calculation']), game=game(d,trial),
                siblingRecord=sibling.exists(), approved=False, mediaRead=False,
                holds=['Prove native file hashes and both panels for reuse and new shots.',
                       'Use a separate scoped capture guard preserving the sibling record.',
                       'Check revised labels and contrast at final inset, including all flipped pieces.',
                       'Verify spoken anchors, game trim and subtitle speed from real audio.',
                       'Recheck source file, credit, use and final evidence.'],
                **coverage_map)


if __name__=='__main__':
    report = plan()
    print(json.dumps({k:v for k,v in report.items() if k not in ('bindings','toFilm')}, indent=2))
