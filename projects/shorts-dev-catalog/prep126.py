"""B80 / Humanity. Check only text evidence and score arithmetic.

bindings[id][tick] is ('pilot', recorded serial) or ('missing', index in toFilm).
The tick is a progress mark, not real time. Only identical in-cue camera states
can share a frame. Keep the original panel trace when using its unmarked image.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

import checks126 as checks
import crowd126 as model
import guide126
import score126 as score

P = Path(__file__).resolve().parent
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/126'
W = D/'work/couriers126-679e5122578e2f09'
CLIP = 'a9eExkaP04g'
DRAFT = 'b1970a97750557cd46aa274d9205c9f25760757826106da02d2bc81a91281b99'


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(path,pin):
    need(path.suffix in ('.json','.jsonl','.py','.txt','.csv'),'Text evidence only')
    raw = path.read_bytes()
    need(sha256(raw).hexdigest()==pin,'Changed '+path.name)
    return raw.decode('utf-8-sig')


def load(path,pin):
    return json.loads(read(path,pin))


def documents():
    d = load(P/'drafts/126-lesson-v2.json',DRAFT)
    base = load(P/d['base'],d['baseSha256'])
    lead = load(P/base['candidateFile'],base['study'])
    review = load(P/'trials/sibling-125-129-story-review-v1.json',d['storyReview'])
    row, = [x for x in review['rows'] if x['n']==126]
    cuts = load(P/'trials/125-128-cut-alternatives-v1.json',d['cutReview'])
    fleet = load(P/'trials/126-127-fleet.json',d['pilot']['fleet'])
    pilot = load(Q/(W.name+'-check.json'),d['pilot']['proof'])
    queue = load(P/'queue.json',lead['queueCheck']['queue'])
    excluded = load(P/'external-completions.json','06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef')
    prior = load(P.parent/'shorts-dev-claude/records/126.json',d['siblingRecord'])
    read(P.parent/'shorts-dev-claude/plans/126.json',prior['planSha'])
    need([x['n'] for x in queue['entries'] if 'B80' in x['refs']]==[126]
         and review['queueSha']==excluded['queue']==lead['queueCheck']['queue']
         and 126 not in {x['n'] for x in excluded['episodes']+cuts['rows']}
         and row['inputsSha256']['projects/shorts-dev-claude/records/126.json']==d['siblingRecord']
         and row['recordPlanSha']==prior['planSha'] and row['sourceFootage'][0]['id']!=CLIP,
         'Scope or separate Factorio record')
    job, = [j for j in fleet['jobs'] if j['n']==126]
    need(job['key']==W.name==d['pilot']['name'] and job['count']==142 and job['kind']=='pilot'
         and job['proof']==W.name+'-check.json','Fleet trial')
    for path,pin in fleet['files'].items():
        if '126' in path:
            read(P/path,pin)
    ref = d['reference']
    study = lead['referenceStudy']
    source = load(Q/'reference-survey.json',ref['survey'])['B80']
    transcript = load(Q.parent/'reference/asr/B80.json',source['transcript'])
    words = [w['timestamp'] for w in transcript['words']]
    need(ref['url']==row['source']==study['url'] and ref['videoSeconds']==study['videoSeconds']
         and ref['docs']==base['docs']==lead['sources'] and lead['fullAudioReviewedByAssistant']
         and source==ref['proof']==study['sources'] and len(source['times'])==64
         and source['source']==row['sourceRecord']['combinedSha'] and source['audio']==transcript['audio_sha256']
         and ref['words']==len(words)==58 and study['check']==base['refmap']['B80']
         and [i for i in range(1,58) if words[i][0]<words[i-1][1]]==[48],'B80 source')
    ids,shots = [],[]
    for beat in ref['beats']:
        a,b = beat['refWords0']
        need(beat['refSec']==[words[a][0],words[b][1]],'Reference span')
        ids.extend(range(a,b+1))
        shots.extend(beat['catalogShots'])
    need(ids==list(range(58)) and shots==list(dict.fromkeys(l['shot'] for l in d['lines'])),'Reference order')
    return d,base,lead,pilot


def lesson(d,base):
    need(d['n']==126 and d['code']=='B80' and d['status']=='draft' and d['localReviewOnly']
         and not any(d[k] for k in ('scriptLocked','pilotAccepted','approvedForNarration','publicUseConfirmed',
             'voiceTimed','humanApproved','finalCapture','videoComplete','uploaded')),'Draft only')
    for k,title in [('title','휴머니티'),('titleEn','Humanity')]:
        need(title in d[k] and len(d[k])<=100 and len(re.findall(r'#\w+',d[k]))==5,k)
    need(len(d['lines'])==len(base['lines'])==63 and len(base['experiments'])==18
         and [i for group in d['controls'] for i in group['ids']]==list(range(1,64)), 'Coverage')
    anchors = {}
    for j,(line,old) in enumerate(zip(d['lines'],base['lines'],strict=True),1):
        need(j==line['id']==old['id'] and line['shot']==old['shot']
             and 0<len(line['ko'])<=22 and 0<len(line['en'])<=36,f'Line {j}')
        words = re.findall(r'\w+',line['ko'])
        spans = anchors[j] = []
        for text in [line['spokenKo'],*d['extraWords'].get(str(j),[])]:
            w = text.split()
            hits = [i for i in range(len(words)) if w==words[i:i+len(w)]]
            need(w and len(hits)==1 and (not spans or hits[0]>=spans[-1]['end']),f'Spoken marker {j}')
            spans.append(dict(begin=hits[0],end=hits[0]+len(w),words=text))
    for j,exp in enumerate(base['experiments'],1):
        shot = f'D{j}'
        need(exp['shot']==shot and exp['cues']==[i for i,v in score.VIEWS.items() if v==j]
             ==[r['id'] for r in d['lines'] if r['shot']==shot] and exp['engine']=='Unity'
             and exp['project']=='unity/VideoEditing' and 'Unity' in exp['why'] and 'Unreal' in exp['why']
             and d['pilot']['cameras'][shot]==[checks.kind(dict(view=j),k) for k in (0,1)],shot)
    return anchors


def game(d,lead):
    src = d['gameSource']
    log = load(Q.parent/src['frameLog'],src['frameLogSha'])
    info = load(D/'game'/CLIP/'evidence.json',src['evidence'])
    candidates = load(P/'trials/124-126-candidates-v1.json',src['manifest'])['episodes']['126']
    stream, = info['probe']['streams']
    clock = log['clock']
    need(d['clip']==lead['id']==src['clip']==info['id']==log['clip']==candidates['clip']==CLIP
         and info['sha256']==src['recordedSha']==log['source']==candidates['file']
         and src['evidence']==log['evidence']==candidates['evidence'] and src['manifest']==log['manifest']
         and all(src[k]==info[k]==v for k,v in log['credit'].items()) and log['credit']==candidates['credits']
         and log['draft']==d['baseSha256']==candidates['draft'] and log['excluded']==lead['avoid']==candidates['avoid']
         and log['decoded'] and log['sourceRehashed'] and clock['timeBase']==src['timeBase']==[1,15360]
         and stream==dict(codec_type='video',width=1920,height=1080,avg_frame_rate='60/1')
         and src['fps']=='60/1' and src['resolution']==log['dimensions']==[1920,1080]
         and clock['packetPts']==list(range(0,42578*256,256)) and not info['publicUseConfirmed']
         and all(x['localReviewOnly'] and not any(x[k] for k in
                 ('sourceAudio','selected','continuousPlayback','publicUseConfirmed')) for x in (log,src))
         and not src['seen'],'Game evidence')
    names = ['G1a','G1b','G2a','G2b']
    need(list(log['shots'])==list(src['sourceWindows'])==names
         and len(log['excluded'])==6 and all(r['n']==76 for r in log['excluded']),'Prior coverage')
    for name,window in zip(names,lead['windows'],strict=True):
        r,spec = log['shots'][name],src['sourceWindows'][name]
        shot = d['gameCandidates'][name[:2]]
        a,b = spec['nativeFrames']
        need(name in shot['windows'] and not shot['confirmed'] and not r['confirmed']
             and shot['cues']==spec['cueIds']==r['cues']==[l['id'] for l in d['lines'] if l['shot']==name[:2]]
             and all(r[k]==v for k,v in window.items()) and r['viewport']==spec['crop']==[420,0,1080,1080]
             and [a,b]==[r['firstFrame'],r['endExclusive']] and [a/60,b/60]==spec['seconds']==[r['start'],r['end']]
             and [256*a,256*b]==spec['pts']==[r['startPts'],r['stopPts']] and r['pts']==clock['packetPts'][a:b]
             and len(r['pixels'])==len(r['fullFrameHashes'])==b-a
             and not (r['adjacentEqualCrops'] or r['adjacentEqualFrames'])
             and all(b/60<=x['start'] or a/60>=x['end'] for x in log['excluded']),name)
    return src['sourceWindows']


def native(d,base,lead,pilot):
    cfg = pilot['inputs']
    need(cfg==load(Q/(W.name+'-attempt.json'),d['pilot']['attempt'])
         and cfg['source']=='B80' and cfg['plan']==d['baseSha256'] and cfg['study']==base['study']
         and cfg['assets']==lead['hashes']['assets'] and cfg['support']['score126.py']==d['pilot']['score']
         and Path(pilot['capture'])==W and cfg['count']==len(pilot['checks'])==len(pilot['frames'])==142
         and not any(pilot[k] for k in ('flags','visualReview','humanApproved','finalCapture','gameplayReviewed'))
         and not d['pilot']['visualReview'] and not d['pilot']['mediaOpened'],'Sample proof')
    need(read(W/'done.txt',d['pilot']['done']).strip()==f"{cfg['engine']['version']} 142"
         and read(W/'geometry.txt',pilot['geometry']).split(' | ')[0]==read(W.with_suffix('.txt'),cfg['settings']).strip(),
         'Native settings')
    files = {k:read(W/k,v) for k,v in pilot['telemetry'].items()}
    timing = checks.timing(files['timing.csv'])
    medians = timing['medianMs']
    need(timing==pilot['measurements'] and {k:round(v,2) for k,v in medians.items()}==d['pilot']['mediansMs']
         and medians['hidden']*2 < medians['both'] and abs(medians['both']-medians['paused'])<.01
         and model.report()==pilot['model']==lead['testDesign']
         and checks.solver(files['model.txt'],files['projection.txt'])==pilot['solver'],'Measured trial')
    traces = list(map(json.loads,read(W/'trace.jsonl',pilot['trace']).splitlines()))
    need(len(traces)==284,'Camera pairs')
    rows = map(json.loads,read(W.with_suffix('.jsonl'),cfg['score']).splitlines())
    ids = {}
    for j,(r,raw,saved) in enumerate(zip(score.pilot(),rows,pilot['checks'],strict=True)):
        probe,flags = checks.assess(r,j,traces[2*j:2*j+2])
        need(r==raw and not flags and all(saved[k]==v for k,v in probe.items())
             and min(saved['contrast'])>=6 and saved['captions']=={
                 lang:list(guide126.titles(r,lang,medians)) for lang in ('ko','en')},f'Camera {j}')
        ids[r['id'],r['tick']] = j
    need(checks.comparisons(ids,pilot['checks'],pilot['frames'])==pilot['comparisons'],'Trial comparison')
    return ids


def events():
    state = lambda i,t: score.expected(score.pose(i,t))
    need(state(26,0)['candidates']==35 and state(27,0)['nearby']==8
         and [score.pose(29,t)['phase'] for t in (0,20,40,60)]==[0,1,2,3]
         and [(state(i,t)['current'],state(i,t)['remembered']) for i,t in
              [(31,29),(31,30),(32,49),(32,50)]]==[(0,0),(1,0),(1,0),(1,1)],'Neighbour delay')
    need([score.pose(37,t)['step'] for t in (7,8,23,38,53)]==list(range(5))
         and [state(i,60)[k] for i,k in ((44,'scattered'),(47,'packed'))]==[4,1]
         and [state(54,t)['action'] for t in (29,30)]==[4092,1]
         and [state(56,t)['first'] for t in (29,30)]==[1,0]
         and [state(57,t)['action'] for t in (15,30,45)]==[1,2,3], 'Tray order')
    column = [state(53,t)['action'] for t in (6,12,18,24)]
    need(column==[0,4,8,12],'First column')
    return dict(enter=[31,30],seen=[32,50],firstColumn=column,secondCard=[54,30],
                evicted=[56,30],returns=[[57,t] for t in (15,30,45)])


def coverage(ids,frames):
    # Unity uses tick only in trace metadata. Keep id, clock, step, group and both switches.
    def key(i,t):
        row = score.pose(i,t)
        del row['tick']
        return tuple(row.items())
    known,missing,shots,bindings = {},{},[],{}
    for (i,t),j in ids.items():
        first = known.setdefault(key(i,t),j)
        pin = frames[f'{j:05}.png']
        need(re.fullmatch('[a-f0-9]{64}',pin) and pin==frames[f'{first:05}.png'],'Different raw state')
    for i in score.VIEWS:
        refs = bindings[i] = []
        for t in range(61):
            k = key(i,t)
            if k in known:
                refs.append(('pilot',known[k]))
            else:
                if k not in missing:
                    missing[k] = len(shots)
                    shots.append([i,t])
                refs.append(('missing',missing[k]))
    reused = sum(k=='pilot' for row in bindings.values() for k,j in row)
    return dict(fullTicks=sum(map(len,bindings.values())),pilotTicks=reused,fullStates=len(known)+len(shots),
                pilotStates=len(known),missingStates=len(shots),bindings=bindings,toFilm=shots,
                nativeRanges={i:[i,0,61] for i in bindings})


def plan():
    d,base,lead,pilot = documents()
    return dict(n=126,draft=DRAFT,pilot=d['pilot']['proof'],engine='Unity',game=game(d,lead),
                mediaRead=False,approved=False,localReviewOnly=True,voiceTimed=False,selected=False,
                wordRanges=lesson(d,base),events=events(),mediansMs=d['pilot']['mediansMs'],
                holds=['Select actual 1x windows and cover after game sheet and continuity checks.',
                       'Rehash assets, PNGs and game. Review both 375px panels and captions before reuse.',
                       'D15 lower panel: label cards 0/4/8/12, not 0/1/2/3. Hold D14 total until cue 50.',
                       'Check speech, whole words, joins and all reveal points. No public approval.'],
                **coverage(native(d,base,lead,pilot),pilot['frames']))


if __name__=='__main__':
    print(json.dumps({k:v for k,v in plan().items() if k not in ('bindings','toFilm','wordRanges','nativeRanges')},
                     ensure_ascii=False,indent=2))
