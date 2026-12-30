"""Blind review of 21 whole VoxCPM2 takes. No PCM joins or caption interpolation."""
from fractions import Fraction
import math
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
import wave

import numpy as np

import speech_review as speech
import voice130 as voice
from series import D, P, R, W, approved, guard, read, reserve, sha
from voice130 import require

RUNNER = R/'qwen3-tts/review_project_narration.py'
PYTHON = R/'qwen3-tts/.venv/Scripts/python.exe'
DRIVER = Path(__file__)
RATE = 24000
MIN_SCORE = .80  # Review trigger only if an explicit word score exists.
LONGEST = .65  # channel_voice.LONGEST


def sample(t):
    require(type(t) in (int,float) and math.isfinite(t),'Missing word time')
    value = Fraction(str(t))*RATE
    require(value.denominator==1,'Off-grid ASR time')
    return int(value)


def align(scene,raw,samples):
    """Exact whole-word coverage, no guessed split of a word shared by cues."""
    words = []
    for i,w in enumerate(raw['words']):
        a,b = map(sample,w['timestamp'])
        text = speech.clean(w['text'])
        require(text and (words[-1][2] if words else 0)<=a<b<=samples,
                f'Word {i} missing, overlapping, zero-length or outside audio')
        for key in ('confidence','probability','score'):
            if key in w:
                q = w[key]
                require(type(q) in (int,float) and MIN_SCORE<=q<=1,f'Word {i} uncertain')
        words.append((text,a,b))
    require(words and ''.join(w[0] for w in words)==speech.clean(raw['text'])==
            speech.clean(scene['text']), 'Transcript differs from the spoken script')
    cues,i = [],0
    for cue in scene['cues']:
        start = i
        expected = speech.clean(cue['ko'])
        while expected and i<len(words) and expected.startswith(words[i][0]):
            expected = expected[len(words[i][0]):]
            i += 1
        require(i>start and not expected, f"Cannot isolate cue {cue['id']} at whole words")
        cues.append(dict(id=cue['id'],shot=scene['shot'],firstWord=start,afterWord=i,
                         start48=words[start][1]*2,end48=words[i-1][2]*2))
    require(i==len(words),'Unassigned words')
    return cues,words


def drops(pcm,words):
    """400 ms native RMS every 100 ms. Compare sustained falls with nearby speech."""
    signal = np.frombuffer(pcm,'<i2').astype('float64')/32768
    win,hop = 19200,4800
    active = {}
    for i,a in enumerate(range(0,len(signal)-win+1,hop)):
        if any(2*start<=a+win//2<2*end for _,start,end in words):
            active[i] = 10*math.log10(max(1e-12,float(np.mean(signal[a:a+win]**2))))
    # Compare five consecutive spoken centres with up to 2 s on either side.
    out = []
    for i in active:
        if not all(j in active for j in range(i,i+5)):
            continue
        ref = [v for j,v in active.items() if i-20<=j<i or i+5<=j<i+25]
        if len(ref)<5:
            continue
        base = median(ref)
        fall = base-max(active[j] for j in range(i,i+5))
        if fall>=6:
            out.append(dict(firstCenter48=i*hop+win//2,referenceDb=round(base,2),minDropDb=round(fall,2)))
    return out


def compare(rows):
    mid = median(r['activeMedianDb'] for r in rows)
    joins = []
    for row in rows:
        row['relativeDb'] = round(row['activeMedianDb']-mid,2)
        for tag,issue in [('tail',not row['tailOk']),('clip',row['clip']),
                          ('decline',row['secondMinusFirst']<-5),('level',abs(row['relativeDb'])>5),
                          ('localDrop',row['drops']),('longWordGap',row['longGaps'])]:
            if issue:
                row['holds'].append(tag)
    for prev,row in zip(rows,rows[1:]):
        gap = prev['samples48']/48-prev['lastActiveMs']+row['firstActiveMs']
        delta = round(row['activeMedianDb']-prev['activeMedianDb'],2)
        flags = []
        if abs(delta)>=3:
            flags.append('joinLevel')
        if gap<0 or gap>LONGEST*1000:
            flags.append('joinGap')
        joins.append(dict(before=prev['id'],after=row['id'],naturalGapMs=round(gap,3),
                          deltaDb=delta,holds=flags))
    return joins


def pcm(file,pin,count,rate):
    require(file.resolve()==D.resolve()/file.relative_to(D) and sha(file)==pin,'Changed audio')
    with wave.open(str(file)) as f:
        require(f.getparams()[:5]==(1,2,rate,count,'NONE') and count>0,'Wrong PCM format')
        data = f.readframes(count)
    require(len(data)==count*2,'Incomplete PCM')
    return data


def inputs():
    doc = voice.inspect()
    if doc is None:
        return None
    fingerprint = voice.digest(doc)
    dest = voice.HOME/('vox-'+fingerprint[:16])
    root = dest/'asr'
    result = dest/'result.json'
    if not result.is_file():
        return None
    v = read(result)
    book = read(dest/'native/takes.json')
    ids = [r['id'] for r in doc['scenes']]
    require(v['n']==130 and v['fingerprint']==fingerprint and read(dest/'request.json')==doc
            and v['inputSha']==sha(dest/'request.json') and v['takesSha']==sha(dest/'native/takes.json')
            and set(book)==set(ids) and v['needsReview']==[k for k in ids if book[k]['off']>1]
            and v['nativeRate']==48000 and v['asrRate']==RATE and v['scriptSha']==sha(root/'input.json')
            and read(root/'input.json')==dict(scenes=[dict(id=k,lines=['']) for k in ids]),
            'Wrong request, voice results or blind script')
    for scene,r in zip(doc['scenes'],v['items'],strict=True):
        k = scene['id']
        require(r['id']==k and r['shot']==scene['shot'] and book[k]['text']==scene['text']
                and r['file']==f'native/{k}.wav' and r['asrFile']==f'asr/chunks/{k}-scene.wav'
                and r['samples']==2*r['asrSamples'],'Wrong scene mapping')
        native = pcm(dest/r['file'],r['sha256'],r['samples'],48000)
        require(voice.for_asr(native)==pcm(dest/r['asrFile'],r['asrSha'],r['asrSamples'],RATE),
                'ASR copy differs from the intact take')
    require(sha(RUNNER)=='49cc78bb7ae7b0888789a1f096448c809624f81b7a2e1501c852604c7fd182ce'
            and sha(P/'speech_review.py')=='487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a'
            and PYTHON.is_file() and (speech.model/'model.safetensors').is_file(),'Inspect ASR tools')
    meta = dict(n=130,plan=doc['planSha'],voice=sha(result),runner=sha(RUNNER),
                driver=sha(DRIVER),model=str(speech.model),python=sha(PYTHON))
    return root,doc,v,meta


def audit(root,doc,v,meta):
    report = root/'voice.asr-review.json'
    info = read(report)
    require(info['complete'] is True and info['sceneCount']==21,'Incomplete blind report')
    rows = []
    for scene,r,check in zip(doc['scenes'],v['items'],info['scenes'],strict=True):
        k = scene['id']
        file = root/'asr'/(k+'.json')
        raw = read(file)
        ac = check['acousticChecks']
        require(check['scene']==raw['scene']==k and check['expected']==''
                and check['recognized']==raw['text'] and ac['sampleRate']==RATE
                and round(ac['duration']*RATE)==r['asrSamples']
                and raw['audio_sha256']==r['asrSha']==check['audio_sha256'],'Changed ASR result')
        holds = ['channelReadback'] if k in v['needsReview'] else []
        try:
            cues,words = align(scene,raw,r['asrSamples'])
        except (KeyError,ValueError,TypeError) as exc:
            holds.append(str(exc))
            cues,words = [],[]
        gaps = [dict(afterWord=i,gap48=2*(b[1]-a[2])) for i,(a,b) in enumerate(zip(words,words[1:]))
                if b[1]-a[2]>RATE*LONGEST]
        measured = speech.flags(root.parent/r['asrFile'],dict(words=[]))
        measured.pop('overlapsOrInvalid')  # Validated directly by align, even for missing timestamps.
        native = pcm(root.parent/r['file'],r['sha256'],r['samples'],48000)
        rows.append(dict(id=k,shot=scene['shot'],samples48=r['samples'],asrSha=sha(file),
                         expected=scene['text'],recognized=raw['text'],tailOk=ac['endingHeuristicPassed'],
                         holds=holds,cues=cues,longGaps=gaps,drops=drops(native,words) if words else None,
                         **measured))
    joins = compare(rows)
    mapped = [c['id'] for row in rows for c in row['cues']]
    return dict(**meta,jobSha=sha(root/'job.json'),reportSha=sha(report),
                items=rows,joins=joins,wordScoreFloorIfPresent=MIN_SCORE,
                mapped=mapped,allBoundaries=mapped==list(range(1,61)),
                needsReview=[r['id'] for r in rows if r['holds']],
                joinHolds=[j['after'] for j in joins if j['holds']],
                listened=False,consolidated=False,accepted=False)


def transcribe(root,doc,meta,manifest,cfg):
    voice.verify_sources(doc)
    g = guard()
    voice.field.idle(g)
    require(approved.headroom()[0]>=9216,'ASR requires 9 GiB')
    with reserve('asr'):
        lease = read(g.LEASE)
        require(all(g.ours(r) and r['pid']==os.getpid() and g.alive(r)
                    for r in (lease,read(voice.WORKER))) and lease['phase']=='asr'
                and not any(p!=voice.WORKER for p in W.glob('*worker.json'))
                and not (W/'remaining98.stop').exists() and not any(W.glob('*-wait.json')),
                'Stop requested or lease changed')
        for path in W.glob('*-session.json'):
            r = read(path)
            require(g.ours(r) and not g.alive(r) and not g.alive(r.get('child')),'Session active')
        require(inputs()[-1]==meta and not (root/'asr').exists() and not any(root.glob('voice.asr-*'))
                and not (root/'job.json').exists() and not manifest.exists(),'Inspect any previous attempt')
        require(not g.busy_reason(own_token=lease['token']) and approved.headroom()[0]>=9216,'ASR busy')
        voice.save(manifest,cfg)
        voice.save(root/'job.json',dict(**meta,manifestSha=sha(manifest)))
        subprocess.run([PYTHON,'-B','-u','-X','utf8',RUNNER,'--project',P.name,
                        '--manifest',manifest.relative_to(R),'--model',speech.model,'--device','cuda'],
                       cwd=R,env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1'),
                       creationflags=subprocess.CREATE_NO_WINDOW,check=True)


def once(key,bundle):
    require(bundle is not None and key==voice.digest(bundle[-1]),'Inspect 130 voice fingerprint first')
    root,doc,v,meta = bundle
    manifest = P/'voice-settings'/('130-vox-'+meta['voice'][:20]+'.json')
    cfg = dict(slug=P.name,paths=dict(script=(root/'input.json').as_posix()),
               tts=dict(outputDir=root.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70))
    if not (root/'job.json').exists():
        require(not manifest.exists() and not (root/'asr').exists() and not (root/'audit.json').exists()
                and not any(root.glob('voice.asr-*')),'Inspect existing ASR evidence before reserving')
        transcribe(root,doc,meta,manifest,cfg)
    require(read(manifest)==cfg and read(root/'job.json')==dict(**meta,manifestSha=sha(manifest))
            and inputs()[-1]==meta,'Inputs changed during review')
    out = audit(*bundle)
    target = root/'audit.json'
    if target.exists():
        require(read(target)==out,'Audit changed')
    else:
        voice.save(target,out)
    print(target,sha(target),'mapped',len(out['mapped']),'review',out['needsReview'],'joins',out['joinHolds'])
    return 3 if out['needsReview'] or out['joinHolds'] or not out['allBoundaries'] else 0


if __name__=='__main__':
    bundle = inputs()
    if len(sys.argv)==1:
        print('Awaiting 21 complete locked recordings.' if bundle is None else
              ('ASR fingerprint',voice.digest(bundle[-1]),'existing job',(bundle[0]/'job.json').exists()))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        sys.exit(once(sys.argv[2],bundle))
    else:
        raise SystemExit('Inspect first, then --once <ASR fingerprint>')
