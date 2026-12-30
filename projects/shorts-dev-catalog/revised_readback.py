"""Word edges from fresh, blind channel readings of locked catalog shots."""
import os
from pathlib import Path
import subprocess
import sys

from readback130 import MIN_SCORE, RATE, LONGEST, RUNNER, PYTHON, align, compare, drops, pcm, speech
from series import P, R, W, approved, guard, read, reserve, sha
import revised_voice as voice
from revised_voice import require

DRIVER=Path(__file__)


def inputs(n):
    doc = voice.inspect(n)
    if doc is None:
        return None
    fingerprint = voice.digest(doc)
    dest = voice.binding(n).HOME/('vox-'+fingerprint[:16])
    root = dest/'asr'
    result = dest/'result.json'
    if not result.is_file():
        return None
    v = read(result)
    book = read(dest/'native/takes.json')
    ids = [r['id'] for r in doc['scenes']]
    require(v['n']==n and v['fingerprint']==fingerprint and read(dest/'request.json')==doc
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
    require(sha(P/'readback130.py')=='ab683d479f4ebe8493662358c013e04c0c6485f5a966f710d9aecaad33b8fc91'
            and sha(RUNNER)=='49cc78bb7ae7b0888789a1f096448c809624f81b7a2e1501c852604c7fd182ce'
            and sha(P/'speech_review.py')=='487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a'
            and PYTHON.is_file() and (speech.model/'model.safetensors').is_file(),'Inspect ASR tools')
    meta = dict(n=n,plan=doc['planSha'],voice=sha(result),runner=sha(RUNNER),
                driver=sha(DRIVER),model=str(speech.model),python=sha(PYTHON))
    return root,doc,v,meta


def audit(root,doc,v,meta):
    report = root/'voice.asr-review.json'
    info = read(report)
    require(info['complete'] is True and info['sceneCount']==len(doc['scenes']),'Incomplete blind report')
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
                mapped=mapped,allBoundaries=mapped==list(range(1,voice.LOCKS[doc['n']][1]+1)),
                needsReview=[r['id'] for r in rows if r['holds']],
                joinHolds=[j['after'] for j in joins if j['holds']],
                listened=False,consolidated=False,accepted=False)


def transcribe(root,doc,meta,manifest,cfg):
    n=doc['n']
    voice.verify(n,doc)
    g = guard()
    voice.base.field.idle(g)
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
        require(inputs(n)[-1]==meta and not (root/'asr').exists() and not any(root.glob('voice.asr-*'))
                and not (root/'job.json').exists() and not manifest.exists(),'Inspect any previous attempt')
        require(not g.busy_reason(own_token=lease['token']) and approved.headroom()[0]>=9216,'ASR busy')
        voice.save(manifest,cfg)
        voice.save(root/'job.json',dict(**meta,manifestSha=sha(manifest)))
        subprocess.run([PYTHON,'-B','-u','-X','utf8',RUNNER,'--project',P.name,
                        '--manifest',manifest.relative_to(R),'--model',speech.model,'--device','cuda'],
                       cwd=R,env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1'),
                       creationflags=subprocess.CREATE_NO_WINDOW,check=True)


def once(key,bundle):
    require(bundle is not None and key==voice.digest(bundle[-1]),'Inspect the voice fingerprint first')
    root,doc,v,meta = bundle
    n=doc['n']
    manifest = P/'voice-settings'/(str(n)+'-vox-'+meta['voice'][:20]+'.json')
    cfg = dict(slug=P.name,paths=dict(script=(root/'input.json').as_posix()),
               tts=dict(outputDir=root.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70))
    if not (root/'job.json').exists():
        require(not manifest.exists() and not (root/'asr').exists() and not (root/'audit.json').exists()
                and not any(root.glob('voice.asr-*')),'Inspect existing ASR evidence before reserving')
        transcribe(root,doc,meta,manifest,cfg)
    require(read(manifest)==cfg and read(root/'job.json')==dict(**meta,manifestSha=sha(manifest))
            and inputs(n)[-1]==meta,'Inputs changed during review')
    out = audit(*bundle)
    target = root/'audit.json'
    if target.exists():
        require(read(target)==out,'Audit changed')
    else:
        voice.save(target,out)
    print(target,sha(target),'mapped',len(out['mapped']),'review',out['needsReview'],'joins',out['joinHolds'])
    return 3 if out['needsReview'] or out['joinHolds'] or not out['allBoundaries'] else 0



if __name__=='__main__':
    require(len(sys.argv) in (2,4),'Use an episode number, then --once and the reviewed fingerprint')
    bundle=inputs(int(sys.argv[1]))
    if len(sys.argv)==2:
        print('Incomplete channel recording' if not bundle else
              ('ASR fingerprint',voice.digest(bundle[-1]),'existing job',(bundle[0]/'job.json').exists()))
    else:
        require(sys.argv[2]=='--once','Expected --once')
        sys.exit(once(sys.argv[3],bundle))
