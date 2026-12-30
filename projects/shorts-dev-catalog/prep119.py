"""119 TABS preflight. Text records only, with a proposed 120 Hz cue map for new tests."""
import hashlib
from itertools import groupby
import json
from math import dist, hypot
from pathlib import Path

import decisions
import score119
import sibling_manifest as catalog
from sibling_manifest import require, document

P, ROOT = catalog.PROJECT, catalog.ROOT
R, D = P.parents[1], catalog.STATUS.parent.parent
Q = D/'review/119'
LESSON = P/'drafts/119-revision-20261230.json'
PIN = 'b7dc2a36de03d75787f75a0adc6fea09e7dc4676c18352d0dfe32beee4bb89d1'
CLIP = 'ColqWCqbJhs'
ORDER = 'G1 D1 D2 D3 D4 D5 D6 D7 D8 D9 G2 D10 D11 D12 D13 D14 D15 G3'.split()
# Per-cue *inclusive physical tick endpoints*, NOT a voice or output frame clock.
# Keep the previous overlap samples but land on support on the actual words.
CORRECTED = {34:(0,33), 35:(33,33), 36:(33,35), 39:(32,35), 40:(35,38)}
EVENTS = {
    9: ('발이', (5,6)), 15: ('겹친', (5,)), 18: ('팔꿈치가', (95,)), 19: ('굽혀지죠', (172,)),
    34: ('닿고', (32,33)), 37: ('더 오래', (40,41)), 39: ('오른발부터', (34,35)),
    40: ('왼발도', (36,)), 41: ('정강이를', (48,55)), 52: ('첫 순간부터', (1,5)),
    62: ('일 미터 반쯤', (113,)), 65: ('갈립니다', (600,)),
}


def inputs():
    entries, old, claims, records, pending = catalog.scope()
    require(119 in pending and 119 not in old and 119 in records and entries[119]['refs'] == ['B73']
            and claims[119]['state'] == 'local-final-review', 'Check the catalog and sibling state')
    lesson, pin = document(LESSON)
    policy = document(R/'shared/publishing/video-production-control.json')[0]['scriptDemoEngineChoice']
    require(pin == PIN and lesson['status'] == 'draft' and lesson['localReviewOnly'] is True
            and lesson['policy'] == policy['id'] and policy['pilotBeforeFullCapture']
            and policy['actualGameplaySeparate'] and not policy['automaticApproval']
            and all(lesson[k] is False for k in ('selected','scriptLocked','voiceTimed','finalCapture',
                    'publicUseConfirmed','uploaded','humanApproved','reviewComplete')), 'Revision or policy changed')
    docs, pins = {}, {R/name:digest for name,digest in lesson['inputsSha256'].items()}
    for path, expected in pins.items():
        if path.suffix == '.fbx':
            continue  # compare only the recorded digest in this read-only text check
        require(path.suffix in ('.json','.jsonl','.txt','.runs','.meta','.cs','.py'), 'Non-text input')
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected, f'Changed input {path.name}')
        if path.suffix == '.json':
            docs[path] = json.loads(raw, object_pairs_hook=catalog.unique)
    story = docs[P/'trials/sibling-117-119-story-review-v1.json']
    sibling, = [r for r in story['rows'] if r['n']==119]
    ref, survey = lesson['reference'], docs[Q/'reference-survey.json']['B73']
    entry = docs[P/'queue.json']['sources']['B73']
    words = Q.parent/'reference/asr/B73.json'
    require(lesson['code'] == sibling['code'] == 'B73' and ref['url'] == entry['url'] == sibling['source']
            and ref['videoRecordSha'] == survey['source'] == entry['combinedSha'] == sibling['sourceVideoRecordSha']
            and survey['transcript'] == pins[words] and survey['audio'] == docs[words]['audio_sha256']
            and len(docs[words]['words']) == ref['words'] == 61 and len(survey['times']) == ref['samples'] == 64
            and len(lesson['refmap']['B73']) == len(ref['coverage']) == len(sibling['crosswalk']) == 7,
            'Reference lineage')
    for i, beat in enumerate(sibling['crosswalk']):
        require(ref['coverage'][i] == dict(refmapIndex=i, **{k:v for k,v in beat.items() if k!='comparison'}),
                'Reference beat changed')
    return lesson, docs, pins, sibling


def scenes(lesson):
    require(lesson['n'] == 119 and lesson['game'] == '탭스' and lesson['gameEn'] == 'Totally Accurate Battle Simulator'
            and all(game in title.split('#')[0] and title.count('#') == 5
                    for game,title in [('탭스',lesson['title']), ('TABS',lesson['titleEn'])]), 'TABS title')
    require([r['id'] for r in lesson['lines']] == list(range(1,68)), 'Cue order')
    result = []
    for i,(shot,group) in enumerate(groupby(lesson['lines'],key=lambda r:r['shot']),1):
        rows = list(group)
        require(all(row['ko'].strip() and row['en'].strip() for row in rows), 'Unpaired line')
        text = ' '.join(r['ko'] for r in rows)
        result.append(dict(id=f's{i:02}',shot=shot,cues=rows,text=text,textSha=hashlib.sha256(text.encode()).hexdigest()))
    require([x['shot'] for x in result] == ORDER, 'TABS lesson order')
    return result


def candidate(shot, game, prior):
    """Keep the full old field of view in a 984 px square without magnification."""
    a,b = game['sourceFrames60']
    x,y,w,h = game['oldCrop']
    require(game['confirmed'] is False and game['clip'] == prior['src'] == CLIP
            and game['oldCrop'] == prior['crop'] and 0 <= a < b
            and game['sourceSec'] == prior['sourceSec'] == [round(t/60,6) for t in (a,b)]
            and b-a == prior['f60'][1]-prior['f60'][0], f'{shot} source edit')
    # Only a search hint for a zero-origin 60000/1001 stream, never a PTS assignment.
    require(game['nominalPtsFrameRange'] == [(t*1000+1000)//1001 for t in (a,b)], 'Rate conversion')
    u,v = max(0,min(1920-984,x+(w-984)//2)), max(0,min(1080-984,y+(h-984)//2))
    require(u<=x<x+w<=u+984 and v<=y<y+h<=v+984, 'Cannot preserve the previous viewport')
    return dict(cues=game['cues'], clip=CLIP, candidateF60=[a,b], viewportXYWH=[u,v,984,984],
                inspect=game['reshoot'], confirmed=False, sourceAudio=False, sourcePts=None)


def games(lesson, docs, pins, sibling):
    record = docs[catalog.SIBLING/'records/119.json']
    edit = docs[ROOT/'work/119/edit.json']
    require(record['planSha'] == edit['planSha'] == pins[catalog.SIBLING/'plans/119.json']
            and record['shots'] == edit['shots'] and record['frames'] == 1561, 'Prior package')
    ev = ROOT/'game'/CLIP/'evidence.json'
    info, src = docs[ev], lesson['gameSource']
    stream, = info['probe']['streams']
    require(info['id'] == src['id'] == CLIP and ev.parent/info['name'] == Path(src['file'])
            and src['evidenceSha'] == pins[ev] and src['videoRecordSha'] == info['sha256']
            and src['licenseRecord'] == info['license'] and all(src[k] == v for k,v in sibling['sourceFootage'][0].items())
            and info['localReviewOnly'] and not info['publicUseConfirmed'] and info['silentVideoOnly']
            and (stream['width'],stream['height'],stream['avg_frame_rate']) == (1920,1080,'60000/1001'),
            'TABS evidence only')
    slots = {}
    for shot, old in [('G1','G1'), ('G2','P1'), ('G3','G2')]:
        g = lesson['gameCandidates'][shot]
        require(g['siblingShot']==old and g['cues']==[l['id'] for l in lesson['lines'] if l['shot']==shot],
                'Shot mapping')
        slots[shot] = candidate(shot,g,sibling['shots'][old])
    spans = sorted(s['candidateF60'] for s in slots.values())
    require(all(a[1]<=b[0] for a,b in zip(spans,spans[1:])), 'Repeated gameplay')
    return slots


def support(frames, item):
    """A solver impulse against a floor, excluding proximity and zero impulses at edges."""
    for frame in frames:
        for hit in frame['hits']:
            if (hit['item']==item and hit['method']=='solver' and hit['normal']['y']>0
                    and hit['impulse']['y']>0):
                return frame['tick'],hit['tread']
    raise ValueError('Missing support impulse')


def xyz(v):
    return v['x'],v['y'],v['z']


def facts(replay, report, pins):
    tests = {'levelBalls':{0:(33,0),1:(33,0)}, 'stepBalls':{0:(33,0),1:(41,1)},
             'flat':{9:(35,0),12:(36,0),11:(48,0)}, 'stairs':{9:(35,0),12:(36,0),11:(55,1)},
             'carry':{12:(6,0)}}
    starts, data = {}, {}
    for key,last in score119.TRIALS.items():
        path = replay/(key+'.jsonl')
        require(pins[path]==report['native'][path.name], 'Replay input')
        with path.open(encoding='utf-8-sig') as f:
            meta = json.loads(next(f))
            starts[key] = meta['first']
            require(meta['name']==key and meta['last']==last and abs(meta['step']*120-1)<1e-6, 'Simulation rate')
            if key not in tests and key not in ('loose','joined','rest','shoulder','zero'):
                continue
            frames = [json.loads(line) for line in f]
        require([row['tick'] for row in frames] == list(range(meta['start'],last+1)), 'Simulation sequence')
        for item, event in tests.get(key,{}).items():
            require(support(frames,item) == event, f'Check {key} part {item}')
        data[key] = {f['tick']:f for f in frames if f['tick'] in (0,1,5,113,172,600)}
    def span(key,t):
        arm,forearm = data[key][t]['pieces'][3:5]
        require((arm['name'],forearm['name'])==('rArm','rForearm'), 'Elbow centres')
        return round(dist(xyz(arm['p']),xyz(forearm['p']))*100,1)
    spacing = [[span(k,t) for k in ('loose','joined')] for t in (0,172)]
    speeds = [[round(hypot(*xyz(data[k][t]['pieces'][3]['v'])),2) for k in ('rest','shoulder')] for t in (1,5)]
    travel = [round(data[k][113]['travel'],4) for k in ('zero','carry')]
    require(spacing==[[29.6,29.6],[105.8,30.0]] and speeds==[[.14,.55],[.52,.09]]
            and travel==[-.2262,1.5413], 'Elbow, arm or pelvis changed')
    return starts, dict(firstSupportTickTread=tests, centreCmAt0And172=spacing,
                        armSpeedAt1And5=speeds, pelvisMetresAt113=travel)


def scheduled(cue, position, starts):
    """A candidate row for the Unity replay. Position is 0..60 within a cue."""
    row = score119.pose(cue,position)
    if cue not in CORRECTED:
        return row,score119.resolve(row,starts)
    a,b = CORRECTED[cue]
    row.update(a=a,b=b,event='',style=0)
    return row,(a*(60-position)+b*position+30)//60


def landmarks(lesson, checks, starts):
    anchors = []
    for cue, (word, ticks) in EVENTS.items():
        line = lesson['lines'][cue-1]
        require(line['ko'].count(word)==1, f'Anchor {cue}')
        for t in ticks:
            options = [row for k in range(61) for row,v in [scheduled(cue,k,starts)] if v==t]
            require(options, f'Unreachable event {cue}/{t}')
            row = options[-1]
            samples = [r['frame'] for r in checks if r['id']==cue and r['time']==t]
            # Only D9's right foot crosses the previous cue boundary. ImpactLab119V3
            # uses the view, trial pair and time for D9. Cue-dependent skin is D3 only.
            adjacent = [r['frame'] for r in checks if (cue,t)==(39,35) and r['id']==40
                        and r['view']==9 and r['time']==35 and r['exposures']==[35]*4]
            anchors.append(dict(id=cue,shot=line['shot'],phrase=word,physicsTick=t,row=row,
                                sampleCandidates=samples, adjacentCandidates=adjacent,
                                needsSample=not (samples or adjacent)))
    return anchors


def build():
    lesson,docs,pins,sibling = inputs()
    require(__debug__, 'Run without -O for decisions.check')
    env = decisions.inventory()
    found = decisions.check(119,lesson,env,False)
    pilot = lesson['pilot119_v3']
    path = Q/'impact119v3-1802c4f145d92800-check.json'
    check = docs[path]
    replay = D/'work/impact119-df76aad4a9adc55d'
    capture = D/'work/impact119v3-1802c4f145d92800'
    require(pins[path]==pilot['reportSha'] and Path(check['replay'])==replay and Path(check['capture'])==capture
            and check['sourceReceipt']==pins[Q/(replay.name+'-check.json')]
            and check['inputs']==docs[Q/(capture.name+'-attempt.json')] and check['inputs']['engine']==env['Unity']
            and check['inputs']['solverRerun'] is False and check['observed']['flags']==pilot['physicsFlags']
            and not check['flags'] and not check['finalCapture'] and not check['visualReview']
            and len(check['frames'])==len(check['checks'])==208 and check['phoneWidth']==375
            and pins[capture/'trace.jsonl']==check['native']['trace.jsonl'], 'Trial identity')
    require(all(x['inputsFound'] and x['engine']=='Unity' for x in found)
            and {a for x in found for a in x['assets']}==set(lesson['assetSelection']['active'])
            and check['inputs']['assets']=={name:pins[R/name] for name in lesson['assetSelection']['inputs']},
            'Trial asset records')
    starts, observations = facts(replay,check,pins)
    traces = (capture/'trace.jsonl').read_text('utf-8-sig').splitlines()
    require(len(traces)==832, 'Camera records')
    for i,(pose,sample) in enumerate(zip(score119.pilot(),check['checks'],strict=True)):
        t = score119.resolve(pose,starts)
        exposures = [0 if pose['view'] in (5,10) else t,t]*2
        require(sample['frame']==i and sample['time']==t and sample['exposures']==exposures
                and all(sample[k]==pose[k] for k in ('id','view','tick')), 'Pilot slot')
        for j,line in enumerate(traces[4*i:4*i+4]):
            r = json.loads(line)
            require((r['frame'],r['panel'],r['column'],r['time'],r['trial'])==
                    (i,j//2,j%2,exposures[j],pose['right' if j%2 else 'left'])
                    and all(r[k]==pose[k] for k in ('id','view','tick')), 'Camera mismatch')
    for exp in lesson['experiments']:
        proof = exp['priorEvidence']
        for frame,tick in zip(proof['pilotFrames'],proof['physicsTicks'],strict=True):
            row = check['checks'][frame]
            require(row['time']==tick and row['id'] in exp['cues'], 'Wrong trial example')
    return dict(n=119, draft=lesson, draftSha=PIN, scenes=scenes(lesson), gameSlots=games(lesson,docs,pins,sibling),
                observations=observations, trialStarts=starts, landmarks=landmarks(lesson,check['checks'],starts),
                localReviewOnly=True, scriptLocked=False, voiceTimed=False, mediaVerified=False,
                holds=['Check original silent game bytes, PTS, crop and continuous motion for each shot. '
                       'Replace G3 if the soldier or landing is hidden.',
                       'Verify FBX and trial image bytes. Inspect new event poses and both guides at 375px. '
                       'The old red fill includes contact offsets. Use support impulses for D8 and D9.',
                       'D4 uses centre spacing. D12 is unpushed vs pushed, both moving. '
                       'D14 shows backwards vs forwards at tick 113. Review actual words before timing.'])


if __name__=='__main__':
    data = build()
    print(json.dumps(dict(n=119, draftSha=PIN, scenes=len(data['scenes']), candidates=data['gameSlots'],
                          observations=data['observations'], pickups=[r for r in data['landmarks'] if r['needsSample']],
                          recheck=[r for r in data['landmarks'] if r['adjacentCandidates']],
                          holds=data['holds']), ensure_ascii=False, indent=2))
