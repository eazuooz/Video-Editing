"""Balatro #121. Pure text proposal only. No media, reservation, bind or launch path.

build() compares the recorded source studies and supplies proposed paragraphs and
word targets. start_range() tests the eventual *visible* cue frame counts against
the original packet clock. A feasible interval is not a choice of edit points.
"""
from copy import deepcopy
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re

import prep121 as prep
from prep121 import P, D, Q, CLIP, need, score


PREP = '930c843fa91f7dd630d7b5126e6970be8da009fb70c7fbf5376c4c1f34d3014d'
PREVIOUS = 'f695fec7182b48999b29400ec1a5971d4dded7b44cc0be6c3a99838ff9033dd5'
ORDER = ['G1', *[f'D{i}' for i in range(1,7)], 'G2', *[f'D{i}' for i in range(7,18)]]
# Only the simulation plan defines motion ticks. These additional tokens cue
# text or highlights, including the later total after the lift in line 51.
WORDS = {
    1:'세 장이', 2:'직접', 3:'공평할까요', 4:'제가 만든', 5:'똑같이', 6:'파란 칸만',
    7:'한 번', 8:'가능한 번호를', 10:'영 번부터|칠 번까지', 11:'기회는 같아요',
    12:'칸이', 13:'카드를', 17:'나머지죠', 18:'두 바퀴까지는', 19:'육 번과|칠 번이',
    21:'셋 셋 둘', 22:'파란 칸으로', 23:'이 번과|오 번뿐이에요',
    24:'여덟 개 중 두 개|사 분의 일이죠', 25:'소수점은', 26:'육과 사가', 27:'직접 골랐죠',
    28:'컴퓨터가', 29:'한 번', 30:'번호를 다', 31:'더 잘게', 32:'백 칸씩',
    33:'만 칸을', 34:'백 칸이니|일 퍼센트죠', 35:'이천 칸씩', 36:'이십 퍼센트예요',
    37:'난수 함수는', 38:'영부터|삼만 이천칠백육십칠까지', 39:'삼만 이천칠백육십팔',
    40:'같다고 가정해요', 43:'이천칠백육십팔 개가', 45:'네 개씩', 46:'세 개씩이죠',
    48:'팔천 개예요', 49:'이십사 점 사 퍼센트', 50:'이십이 퍼센트', 51:'육천 개뿐이에요',
    52:'십팔 점 삼 퍼센트', 53:'팔 퍼센트', 54:'고칠까요', 55:'여덟 공을',
    56:'육 번이나|칠 번이', 58:'두 번호씩이죠', 59:'세 바퀴까지만',
    60:'이만 구천구백구십구 번까지죠', 62:'삼만 개', 63:'육천 개씩', 64:'이십 퍼센트죠',
    65:'파란 칸도', 66:'삼 분의 일이에요', 67:'꽉 채웠으니까요'
}


def scope():
    prep.read(Path(prep.__file__), PREP)
    prep.read(P.parent/'shorts-dev-claude/records/121.json', PREVIOUS)
    status = json.loads((D/'output/status.json').read_bytes())
    need(status['remaining'].count(121)==1 and 121 not in status['newReady']
         and 121 not in status['excludedClaude'], 'Check #121 scope')
    for f in (P/'plans/121.json', P/'trials/121.json', P/'delivery/121.json', Q/'pilot.json',
              D/'audio/121', D/'output/121'):
        need(not f.exists() and not f.is_symlink(), f'Inspect existing {f}')
    need(not any(Q.glob('voice-*.json')), 'Inspect existing voice receipts')


def anchors(line, motion):
    """Half-open *script* word indices only. Require a separate ASR match later."""
    i = line['id']
    phrases = list(motion)
    if i in WORDS:
        phrases.extend((text,None) for text in WORDS[i].split('|'))
    tokens = re.findall(r'\w+',line['ko'])
    out, end = [], 0
    for text,tick in phrases:
        target = text.split()
        starts = [j for j in range(len(tokens)) if tokens[j:j+len(target)]==target]
        need(len(starts)==1 and starts[0]>=end, f'Check whole phrase in {i}: {text}')
        end = starts[0]+len(target)
        out.append(dict(spokenKo=text, scriptWords=[starts[0],end], tick=tick))
    need(out, f'No anchor {i}')
    return out


def paragraphs(plan):
    groups = []
    for shot,rows in groupby(plan['lines'],key=lambda row:row['shot']):
        cues = list(rows)
        text = ' '.join(c['ko'].strip() for c in cues)
        groups.append(dict(id=f's{len(groups)+1:02}',shot=shot,cues=cues,text=text,
                           textSha=sha256(text.encode()).hexdigest()))
    need([r['shot'] for r in groups]==ORDER and
         [x['id'] for r in groups for x in r['cues']]==list(range(1,68)), 'Interrupted or missing cue')
    return groups


def games(spec,plan,get,en):
    observed = prep.windows(spec,plan,get,en)
    field = get(Path(plan['gameSource']['field']))
    study = get(P/'trials/121-framing-review-v1.json')
    media = get(D/'game'/CLIP/'evidence.json')
    need(field['sourceRehashed'] and field['localReviewOnly'] and not field['publicUseConfirmed']
         and not field['confirmed'] and not media['publicUseConfirmed']
         and media['name']=='game.mp4' and media['probe']['streams'][0]['codec_type']=='video'
         and media['license']=='Creative Commons Attribution license (reuse allowed)'
         and field['credit']=={k:media[k] for k in ('author','url','title','license')}, 'Source scope')
    for name,info in observed.items():
        candidate = info['candidate']
        raw,seen = field['shots'][candidate], study['observations'][candidate]
        begin,stop = info['sourceFrames']
        g = plan['gameCandidates'][name]
        need(raw['shot']==name and [seen['first'],seen['endExclusive']]==[begin,stop]
             and seen['viewport']==raw['viewport'] and seen['detail']==raw['detailSha']
             and seen['offsets']==raw['detailIndices'] and seen['review']==g['observe']
             and len(raw['fullFrameHashes'])==len(raw['pixels'])==stop-begin
             and raw['startPts']==raw['pts'][0] and raw['stopPts']==field['clock']['packetPts'][stop]
             and raw['stopPts']==stop*256, 'Field study '+name)
        targets = []
        for item in g['cueAnchors']:
            i = item['cue']
            frames = [x for x in info['requiredFramePts'] if x[0]-begin in item['offsets']]
            need(frames and set(item['offsets'])<=set(raw['detailIndices']), f'Unobserved cue {i}')
            targets.append(dict(id=i,spokenKo=plan['lines'][i-1]['spokenKo'],action=item['action'],
                                framePts=frames, minEnglishFrames=(len(en[i])*60+17)//18))
        need([t['id'] for t in targets]==g['cues']
             and [f for t in targets for f in t['framePts']]==info['requiredFramePts']
             and sum(t['minEnglishFrames'] for t in targets)==info['minEnglishFrames'],
             'Incomplete action '+name)
        info.update(clip=CLIP,sha256=field['source'],timeBase=g['timeBase'],sourcePts=g['sourcePts'],
                    viewport=g['viewport'],credit=field['credit'],observation=g['observe'],
                    cues=g['cues'],anchors=targets,sourceAudio=False,publicApproval=False,
                    detailSha=seen['detail'],trimAfterVoice=True)
    cover = observed['G1']['sourceFrames'][0]+spec['game']['G1']['coverOffset']
    need(cover==27691 and [cover,cover*256] in observed['G1']['anchors'][0]['framePts']
         and observed['G1']['sourceFrames'][1]<=observed['G2']['sourceFrames'][0], 'Cover or overlap')
    observed['G1']['coverCandidate'] = cover
    return observed


def start_range(slot,lengths):
    """Inclusive source starts for unbroken 60 fps playback given each visible duration.

    Every mandatory sample must appear during its own cue. Verify actual subtitle
    durations and spoken-word events independently once they are measured.
    """
    lo, stop = slot['sourceFrames']
    hi, elapsed = stop-1, 0
    need(len(lengths)==len(slot['anchors'])==len(slot['cues'])>0, 'One length per game cue')
    for target,length in zip(slot['anchors'],lengths):
        need(type(length) is int and length>=target['minEnglishFrames'], 'Game cue duration')
        for frame,pts in target['framePts']:
            need(pts==frame*256, 'Changed packet timestamp')
            lo = max(lo,frame-elapsed-length+1)
            hi = min(hi,frame-elapsed)
        elapsed += length
    hi = min(hi,stop-elapsed)
    need(lo<=hi, 'No continuous game window for these durations')
    return [lo,hi]


def parts(plan,pilot):
    rows,groups = pilot['checks'],{}
    for j,(row,sample) in enumerate(zip(rows,score.pilot(),strict=True)):
        need(row['frame']==j and all(row[k]==sample[k] for k in ('id','tick','view')), 'Pilot row identity')
    for demo,r in zip(plan['experiments'],plan['pilot121_v2']['viewRanges'],strict=True):
        a,b = r['trialFrames']
        shot,ids = demo['shot'],demo['cues']
        keys = [[x['id'],x['tick'],x['frame']] for x in rows[a:b]]
        need(sorted({i for i,_,_ in keys})==ids and all(rows[j]['view']==int(shot[1:]) for _,_,j in keys)
             and demo['newTrialRequired'], 'Missing trial '+shot)
        groups[shot] = dict(engine='Unity',cues=ids,keys=keys,priorEvidence=demo['priorEvidence'],
                            newTrialRequired=True,matchesExplanation=False)
    need([j for x in groups.values() for _,_,j in x['keys']]==list(range(249)), 'Pilot coverage')
    for serial,i,tick,accepted,rejected in ((155,42,60,30000,0),(233,61,29,32768,0),
                                           (234,61,30,30000,2768),(243,62,60,30000,2768)):
        r = rows[serial]
        need((r['id'],r['tick'],r['measured']['accepted'],r['measured']['rejected'])==
             (i,tick,accepted,rejected), 'Redraw threshold')
    return groups


def build():
    scope()
    spec,draft,pilot,get = prep.ledger()
    en = prep.lesson(spec,draft,pilot)
    lead = get(P/'trials/121-lead.json')
    ref = draft['reference']
    need(lead['fullAudioReviewedByAssistant'] and ref['priorAudioReviewed']
         and not ref['continuousReferenceVideoReviewed'] and ref['excluded']['voiceSec']==[41.22,42.72]
         and pilot['inputs']['plan']==draft['inputsSha256']['projects/shorts-dev-catalog/drafts/121-pilot.json'],
         'Inspect source and pilot lineage')
    plan = deepcopy(draft)
    moves = {i:marks for i,marks,_ in spec['actions']}
    need(set(moves)&set(WORDS)=={51} and set(moves)|set(WORDS)==set(range(1,68)), 'Motion cues')
    for line in plan['lines']:
        i = line['id']
        marks = anchors(line,moves.get(i,()))
        line.update(en=en[i],spokenKo=marks[0]['spokenKo'],wordTargets=marks)
    scenes = paragraphs(plan)
    plan.update(story=spec['planSha'],approvedForNarration=False,trialComplete=False,sourceAudio=False,
                gameShots=games(spec,plan,get,en),calculation=prep.math_check(draft),
                guideFixes=spec['guideFixes'],actionNotes={str(i):text for i,_,text in spec['actions']},
                sourceUse='실제 게임은 세 장 중 하나를 선택하고, 별개 장면에서 강화할 두 장을 고른다. '
                          '공과 번호를 이용한 추첨은 이 영상에서 만든 실험이다.')
    coverage = prep.coverage(spec,prep.native(spec,pilot))
    routing = prep.label_gaps(spec)
    experiments = parts(plan,pilot)
    pin = sha256((json.dumps(plan,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()).hexdigest()
    return dict(n=121,plan=plan,proposalSha=pin,scenes=scenes,experiments=experiments,
                simulation=prep.PLAN_SHA,rawPilot=spec['pilotReportSha'],routing=routing,
                coverage=coverage,holds=spec['open'],canBind=False,mediaRead=False,
                humanApproved=False,finalCapture=False,localReviewOnly=True)
