"""Read-only #121 preflight. Run prep121.py via the v1 production launcher.

plan() gives text-only evidence, provisional English lines, and bindings[cue][tick].
A binding is ('pilot', V2 serial) or ('missing', index into toFilm). For a new
pose use score121.pose(*toFilm[index]). Annotate using the requested cue/tick,
never the representative's labels. No media, engine or production imports.
"""
import csv
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
import re

import score121 as score
import tickets121


P = Path(__file__).resolve().parent
R = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q = D/'review/121'
PLAN_SHA = 'b5bc2f15d498c54aea118b758ea83c4bfbe1a5b889fb273cc79c88c0f4605e7e'
CLIP = 'QA1nTTxS46w'


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, pin):
    path = R/path
    need(path.suffix in ('.json','.jsonl','.csv','.txt','.py'), 'Text inputs only')
    raw = path.read_bytes()
    need(sha256(raw).hexdigest()==pin, 'Stale '+path.name)
    return raw.decode('utf-8-sig')


def ledger():
    spec = json.loads(read(P/'trials/121-simulation-plan-v1.json', PLAN_SHA))
    d = json.loads(read(P/spec['plan'], spec['planSha']))
    need(d['n']==spec['n']==121 and d['code']==spec['code']=='B75' and d['clip']==CLIP
         and spec['trialOnly'] and d['localReviewOnly'] and d['status']=='draft'
         and not any(d[k] for k in ('scriptLocked','voiceTimed','pilotAccepted','selected',
                                     'finalCapture','publicUseConfirmed','humanApproved')), 'Scope')
    files = {R/k:read(k,v) for k,v in d['inputsSha256'].items()}
    def get(path):
        return json.loads(files[path])
    queue = get(P/'queue.json')
    skipped = json.loads(read(P/'external-completions.json',
                      '06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef'))
    lead = get(P/'trials/121-lead.json')
    need([row['n'] for row in queue['entries'] if 'B75' in row['refs']]==[121]
         and skipped['queue']==lead['queueCheck']['queue']
         and all(row['n']!=121 for row in skipped['episodes']), 'Queue')
    story = get(R/d['sibling']['sourceFile'])
    row, = [item for item in story['rows'] if item['n']==121]
    for path,pin in row['inputsSha256'].items():
        read(path,pin)
    need(row['code']=='B75' and row['sibling']['source']['clip']==d['sibling']['clip']!=CLIP,
         'Preserve the sibling')
    ref = lead['referenceStudy']['sources']
    transcript = get(D/'review/reference/asr/B75.json')
    need(get(Q/'reference-survey.json')['B75']==ref and ref['audio']==transcript['audio_sha256']
         and len(transcript['words'])==95 and len(d['refmap']['B75'])==7,'Source study')
    shots = []
    for j,(part,beat) in enumerate(zip(d['reference']['coverage'],row['beats'],strict=True)):
        a,b = part['refWords0']
        stamps = [transcript['words'][k]['timestamp'][h] for h,k in enumerate((a,b))]
        need(j==part['refmapIndex'] and beat['refWords0']==[a,b]
             and stamps==part['refVoiceSec']==beat['refSec']
             and part['catalogShots']==beat['catalogShots'], 'Reference timing')
        shots.extend(part['catalogShots'])
    need(len(shots)==19 and set(shots)=={x['shot'] for x in d['lines']}, 'Missing lesson')
    pilot = get(Q/(spec['pilot']+'-check.json'))
    need(spec['pilotReportSha']==d['pilot121_v2']['sha256']==d['inputsSha256'][d['pilot121_v2']['report']],
         'Pilot identity')
    return spec,d,pilot,get


def lesson(spec,d,pilot):
    lines = d['lines']
    need([x['id'] for x in lines]==list(range(1,68)) and len(d['experiments'])==17
         and set(d['cueActions'])=={str(i) for i in range(1,68)},'Cues')
    for j,(e,v) in enumerate(zip(d['experiments'],d['pilot121_v2']['viewRanges'],strict=True),1):
        a,b = v['trialFrames']
        ids = [i for i,n in score.VIEWS.items() if n==j]
        need(e['shot']==v['shot']=='D'+str(j) and e['cues']==ids
             and all(lines[i-1]['shot']==e['shot'] for i in ids)
             and e['engine']=='Unity' and e['project']=='unity/VideoEditing'
             and 'Unreal' in e['why'] and 'Unity' in e['why'] and e['newTrialRequired']
             and all(a<=k<b and pilot['checks'][k]['view']==j for k in e['priorEvidence']['pilotFrames']),
             'Experiment D'+str(j))
    options = spec['enAlternatives']
    need(set(options)=={str(x['id']) for x in lines if len(x['en'])>36},'English omissions')
    en = {x['id']:options.get(str(x['id']),x['en']) for x in lines}
    need(all(0<len(x)<=36 for x in en.values()),'English width')
    for i,marks,_ in spec['actions']:
        words = re.sub('[.,?!]','',lines[i-1]['ko']).split()
        end,last = 0,-1
        for part,t in marks:
            part_words = part.split()
            choices = [a for a in range(len(words)) if words[a:a+len(part_words)]==part_words]
            need(len(choices)==1 and choices[0]>=end and type(t)==int and last<t<=60, 'Anchor '+str(i))
            end,last = choices[0]+len(part_words),t
        need(marks[0][1]==0 and last==60,'Partial move')
    return en


def windows(spec,d,get,en):
    source = d['gameSource']
    field = get(Path(source['field']))
    study = get(P/'trials/121-framing-review-v1.json')
    media = get(D/'game'/CLIP/'evidence.json')
    stream, = media['probe']['streams']
    need([stream['width'],stream['height']]==field['dimensions']==[1920,1080]
         and stream['avg_frame_rate']=='60/1' and media['id']==field['clip']==CLIP
         and field['decoded'] and not field['sourceAudio'] and not field['selected']
         and field['source']==media['sha256']==source['videoRecordSha']
         and field['credit']==study['credit'] and field['excluded']==source['excludedPriorClips'],
         'Game source')
    out = {}
    for name,s in spec['game'].items():
        g = d['gameCandidates'][name]
        candidate = study['prefer'][name]
        r = field['shots'][candidate]
        a,b = s['sourceFrames']
        pts = r['pts']
        need(s['candidate']==g['candidate']==candidate and not g['confirmed']
             and [a,b]==g['sourceFrames60']==[r['firstFrame'],r['endExclusive']]
             and g['timeBase']==field['clock']['timeBase']==[1,15360]
             and g['sourcePts']==[a*256,b*256] and r['viewport']==g['viewport']
             and pts==field['clock']['packetPts'][a:b]==list(range(a*256,b*256,256))
             and not r['adjacentEqualCrops'] and not r['adjacentEqualFrames']
             and s['cues']==g['cues']==[x['id'] for x in d['lines'] if x['shot']==name],
             'Window '+name)
        for used in field['excluded']:
            need(b<=used['start']*60 or a>=used['end']*60,'Overlapping older cut')
        marks = s['mustIncludeOffsets']
        need(set(marks)<=set(r['detailIndices']) and marks==sorted(set(marks)),'Missing action')
        minimum = sum((len(en[i])*60+17)//18 for i in s['cues'])
        need(minimum<=b-a,'English duration')
        out[name] = dict(candidate=candidate, sourceFrames=[a,b], requiredFramePts=[[a+j,pts[j]] for j in marks],
                         minEnglishFrames=minimum, minActionSpan=marks[-1]-marks[0]+1,
                         maxFrames=b-a, confirmed=False)
    return out


def math_check(d):
    r = d['measurements']
    need(all(r[k]==v for k,v in tickets121.report().items()),'Stored measurements')
    # Use full rounds and intersections with consecutive 2,000-slot bands.
    for k,total,width,count,valid in [('small',8,1,3,8),('smallCorrected',8,1,3,6),
                                     ('table',32768,2000,5,32768),('fixed',32768,2000,5,30000)]:
        rounds,extra = divmod(valid,width*count)
        hits = [width*rounds+max(0,min(width,extra-width*j)) for j in range(count)]
        rates = [Fraction(x,valid) for x in hits]
        need(hits==r[k]['grouped'] and total-valid==r[k]['redraw']
             and [float(100*x) for x in rates]==r[k]['percentages']
             and [float(100*(count*x-1)) for x in rates]==r[k]['offsets'],k)
        if k=='table':
            need([float(100*x-20) for x in rates]==r['percentagePoints'],'Percentage points')
    need(score.tally(30001,False)['groups']==[6001,6000,6000,6000,6000], 'One too many')
    return dict(biased=r['table']['grouped'], corrected=r['fixed']['grouped'],
                percentagePoints=r['percentagePoints'], relativePct=r['table']['offsets'],
                accepted=[0,30000], maxValid=29999, firstRedraw=30000)


def key(s):
    """All parameters consumed by the V2 rack, sockets, table and shader."""
    i,v=s['id'],s['view']
    # Preserve all switches used by Marble121.Render and Rack121.
    layout = 16 if v==16 and i in (60,61) else v if v in (8,9,10,12,17) else 0
    return (s['small'],s['large'],layout,i>=10,v==6,v==15 and i>=56,i==34,
            s['taken'],s['seated'],s['back'],s['used'],s['corrected'],
            s['focus'],s['lift'],s['branch'],tuple(s['colours']),
            tuple(s['prizes']),tuple(s['groups']))


def check_trace(j,s,r):
    """Compare both the model and the old Unity class-buffer readback."""
    need((r['serial'],r['id'],r['view'],r['tick'])==(j,s['id'],s['view'],s['tick']), 'Trace identity')
    area = r['areas']
    need(len(area)==96 and min(area)>=0 and area[1]>=950 and sum(area)==1080**2, 'Render classes')
    expected = score.tally(s['used'],s['corrected'])
    need(expected==r['dealt']==r['observed'],'10,000 cells')
    if s['small']:
        compact = s['view']==17
        homes = [val for n in range(6 if compact else 9) for val in score.seat(s,n)]
        need(r['sockets']==homes+[0]*(18-len(homes)) and min(area[2:5])>=2500
             and r['seated']==score.small_counts(s),'Marble sockets')
        for n in range(8):
            state,pt = score.marble(s,n)
            need(r['states'][n]==state and math.dist(pt,r['positions'][2*n:2*n+2])<.01,'Ball path')
            if state in (score.HIDDEN,score.INSIDE):
                need(area[20+n]==0,'Hidden marble')
            else:
                need((3950 if compact else 5650)<=area[20+n]<=(4900 if compact else 6800)
                     and math.dist(pt,r['centres'][2*n:2*n+2])<.7,'Occluded marble')
    else:
        need(not any(area[20:28]) and not any(r['seated']),'Spurious marble')
    if not s['large']:
        return
    bands = ([9900,100,0,0,0] if s['id']==34 else [10000,0,0,0,0]) if s['view']==8 else [2000]*5
    need(r['bands']==bands and r['destinations']==([9999,-1,-1] if s['corrected'] else [9999,0,2767]),
         'Marker or redraw')
    if s['view']==12:
        need(r['edge']==expected['boundary'][3:5],'Layers at 2767 and 2768')
    elif s['id'] in (60,61):
        coords = [x for n in score.TICKETS for x in score.number_path(n,s['branch'])]
        need(math.dist(coords,r['routes'])<.01 and min(area[30:33])>=2000,'Ticket path')
    elif s['view'] in (9,11,13,14,16):
        levels = [max(0,min(2000,n-2000*k)) for n in expected['groups'] for k in range(4)]
        need(r['strata']==levels,'Wrong shelf')


def native(spec,pilot):
    root = D/'work'/spec['pilot']
    cfg = pilot['inputs']
    need(pilot['rails']==spec['native']['rails']==[95,879] and pilot['sampledOnly']
         and not pilot['flags'] and not pilot['finalCapture'] and not pilot['visualReview']
         and root.as_posix()==pilot['capture'] and cfg['entry']=='Yamyam121.Marble121.RunV2'
         and cfg['count']==len(pilot['frames'])==249 and cfg['source']=='B75'
         and json.loads(read(Q/(root.name+'-attempt.json'),pilot['attempt']))==cfg,'V2 pilot')
    for name,pin in cfg['unity'].items():
        read((P/'revision121' if '_v2' in name else P)/(name+'.txt'),pin)
    read(root.with_suffix('.txt'),cfg['settings'])
    geom = read(root/'geometry.csv',pilot['native']['geometry.csv'])
    need(list(csv.DictReader(geom.splitlines()))==[pilot['sourceGeometry']], 'Barrel mesh')
    rows = map(json.loads,read(root.with_suffix('.jsonl'),cfg['score']).splitlines())
    traces = map(json.loads,read(root/'trace.jsonl',pilot['native']['trace.jsonl']).splitlines())
    known = {}
    for j,(s,old,r,item) in enumerate(zip(score.pilot(),rows,traces,pilot['checks'],strict=True)):
        need(s==old and j==item['frame'] and item['seats']==r['seated'] and item['measured']==r['observed']
             and item['states']==r['states'] and item['centres']==r['centres'], 'Pilot row')
        check_trace(j,s,r)
        first = known.setdefault(key(s),j)
        digest = pilot['frames'][f'{j:05}.png']
        need(re.fullmatch('[0-9a-f]{64}',digest) and digest==pilot['frames'][f'{first:05}.png'],
             'Disagreeing pilot duplicates')
    # 30,000 placed before the fix and 30,000 accepted after it look identical.
    need(key(score.pose(42,60))!=key(score.pose(62,60)) and
         pilot['frames']['00155.png']==pilot['frames']['00243.png'], 'Keep the two denominators')
    return known


def coverage(spec,known):
    remaining,shots,rows,by_cue = {},[],{},{}
    closest = math.inf
    for i in score.VIEWS:
        refs = rows[i] = []
        count = len(shots)
        for tick in range(61):
            s = score.pose(i,tick)
            pose = key(s)
            if pose in known:
                refs.append(('pilot',known[pose]))
            else:
                if pose not in remaining:
                    remaining[pose] = len(shots)
                    shots.append([i,tick])
                refs.append(('missing',remaining[pose]))
            if s['small']:
                radius = 38 if s['view']==17 else 45
                points = [p for n in range(8) for state,p in [score.marble(s,n)]
                          if state not in (score.INSIDE,score.HIDDEN)]
                for a,pt in enumerate(points):
                    x,y = pt
                    need(radius<x<1080-radius and 97+radius<y<878-radius,'Ball outside play area')
                    for other in points[:a]:
                        closest = min(closest,math.dist(pt,other)-2*radius)
        if len(shots)>count:
            by_cue[i] = len(shots)-count
    meta = spec['native']
    need(sum(map(len,rows.values()))==meta['allTicks'] and len(known)==meta['pilotStates']
         and len(shots)==meta['uncaptured'] and len(known)+len(shots)==meta['distinct']
         and list(by_cue)==[i for i,_,_ in spec['actions']] and closest>=10, 'Coverage change')
    return dict(bindings=rows,toFilm=shots,missingByCue=by_cue,minimumMarbleGap=closest,
                pilotStates=len(known),missing=len(shots))


def label_gaps(spec):
    """Disk vs proposed text bounds, not a font or media test."""
    new = spec['routeLabels']
    edge = [[score.GRID_X + i%100*score.STEP + 2.5,
             score.GRID_Y + i//100*score.STEP + 2.5] for i in (2767,2768)]
    need(edge==[[450.5,362.5],[456.5,362.5]] and
         all(str(k) in spec['guideFixes']['45'] for point in edge for k in point), 'Grid seam')
    old = [[857,225,178,19],[852,346,80,18],[857,402,178,19],[760,539,80,18],
           [857,579,178,19],[760,716,80,18]]
    def distances(boxes):
        out = []
        for x,y,w,h in boxes:
            nearest = min(math.hypot(max(abs(x-u)-w,0),max(abs(y-v)-h,0))-new['radius']
                          for t in range(61) for n in score.TICKETS
                          for u,v in [score.number_path(n,t/60)])
            out.append(round(nearest,3))
        return out
    boxes = new['boxes']
    for j,(x,y,w,h) in enumerate(boxes):
        need(x-w>670 and x+w<1070 and y-h>97 and y+h<878, 'Box outside routing region')
        for a,b,c,d in boxes[:j]:
            need(abs(a-x)>w+c or abs(b-y)>h+d,'Guide overlap')
    trial = distances(boxes)
    need(min(trial)>=new['requiredGap'] and len(trial)==6, 'Ticket overlaps proposed box')
    return dict(edgeCenters=edge, oldBounds=distances(old), proposedBounds=trial,
                minAt375Inset=round(min(trial)*375*984/1080**2,3))


def plan():
    spec,d,pilot,get = ledger()
    en = lesson(spec,d,pilot)
    windows_by_shot = windows(spec,d,get,en)
    result = coverage(spec,native(spec,pilot))
    return dict(n=121,trial=PLAN_SHA,plan=spec['planSha'],pilot=spec['pilotReportSha'],
                engine='Unity',english=en,game=windows_by_shot,quantities=math_check(d),
                routing=label_gaps(spec),mediaRead=False,approved=False,holds=spec['open'],**result)


if __name__=='__main__':
    print(json.dumps({k:v for k,v in plan().items() if k not in ('english','bindings','toFilm')},
                     ensure_ascii=False,indent=2))
