"""#130 local paired AAC readback. Only --mix can create a single blind ASR job."""
from fractions import Fraction
from pathlib import Path
import os
import re
import subprocess
import sys
import wave

import av
import numpy as np

import cut130
import mix103
import readback130 as blind
import sound130 as sound
from clock130 import IDS, LINES, PLAN, RATE, digest, require
from continuity103 import windows
from series import A, D, P, Q, R, W, approved, guard, read, reserve, sha
from verify103_terms import compare_speech
from voice130 import for_asr, save

ROOT = Q/'130'
SOURCE = {
    'cut130.py':'82eb55e4b44a32354f24c0fb5999d08615fed3c2be659834a63558ec89dd357c',
    'sound130.py':'e28c346b0cf02517c4e2e57d841323f57431363c9152736a2872be023f1ec901',
    'clock130.py':'ea1a86503790ca7f67fa886678e5566c013772b084f09e76631036ba5ccc4058',
    'voice130.py':'8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
    'readback130.py':'ab683d479f4ebe8493662358c013e04c0c6485f5a966f710d9aecaad33b8fc91',
    'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
    'mix103.py':'48db2cf4a26115d478a530117fb715c194f13a034d3d745d9f8383caae1197f3',
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'continuity103.py':'d661998a5fe665bf11df75d1d083f32038271a42f632b3d0d2a996271069fec6',
    'edit103.py':'dae08be6398c13b7d983d5994415991ffb285aeeaebd0130dd7f6ab37720ac90',
}


def canonical(path):
    base = D if path.is_relative_to(D) else R
    part = path.relative_to(base)
    require('..' not in part.parts and path.resolve()==base.resolve(strict=True)/part,
            'Unexpected link or location')
    return path


def locations(pin):
    storage = read(R/'shared/production-storage.json')
    require(D==Path(storage['legacyMediaRoot'])/P.name/'v1' and
            D.resolve(strict=True)==Path(storage['mediaRoot'])/P.name/'v1', 'Storage changed')
    paths = [p for p in ROOT.glob('edition-*/decoded.json') if sha(canonical(p))==pin]
    require(len(paths)==1,'Use the SHA-256 of one decoded 130 pair')
    qa = paths[0].parent
    key = qa.name.removeprefix('edition-')
    require(re.fullmatch('[0-9a-f]{20}',key),'Bad edition')
    return (qa, canonical(W/('edition130-'+key)), canonical(A/'130'/key),
            canonical(qa/'mix-readback'), canonical(P/'voice-settings'/f'130-final-{key}.json'))


def identity(proof,job,encoded):
    require(proof['n']==job['n']==130 and proof['plan']==job['plan']==PLAN
            and proof['frames']==job['frames'] and proof['samples48']==job['samples48']
            and proof['encoded']==encoded and proof['localReviewOnly'] is True
            and proof['humanApproved'] is False
            and {'captioned.mp4','clean.mp4'}<=proof['files'].keys(), 'Wrong decoded pair')


def edition(qa,job):
    # Rebuild the edition identity without opening a renderer or touching the board.
    meta = read(canonical(qa/'inputs.json'))
    key = digest(cut130.encode(meta))[:20]
    require(qa==ROOT/('edition-'+key) and meta['n']==130 and meta['plan']==PLAN and
            meta['voice']==job['voice'] and meta['audit']==job['audit'] and
            meta['pcm']==job['pcmSha'] and meta['frameCount']==job['frames'] and
            meta['clock']==digest(cut130.encode(job)) and meta['music']==sound.MUSIC and
            meta['localReviewOnly'] is True and meta['humanApproved'] is False and
            read(canonical(qa/'timeline.json'))==job and
            read(canonical(qa/'listening.json'))==job['gate'] and
            meta['subtitles']==digest(cut130.encode(read(canonical(qa/'subtitles.json')))),
            'Wrong native assembly or caption clock')


def inputs(pin,qa,dest,media):
    require(__debug__ and sha(blind.RUNNER)==mix103.RUNNER_SHA and
            all(sha(P/name)==value for name,value in SOURCE.items()) and
            (blind.speech.model/'model.safetensors').is_file(), 'Review tools changed')
    job,_,pcm = cut130.build()
    edition(qa,job)
    proof = read(qa/'decoded.json')
    identity(proof,job,sha(canonical(qa/'encoded.json')))
    for name,value in proof['files'].items():
        require(Path(name).name==name and sha(canonical(dest/name))==value, 'Edited file changed')
    for name in ('voice.wav','mix.wav','master.m4a'):
        canonical(media/name)
    canonical(qa/'levels.json')
    levels = sound.verify(media,qa,job,pcm)
    packets = levels['masterPackets']
    require(packets.startswith('SHA256=') and len(packets)==71 and
            all(sound.audio_hash(f)==packets for f in
                (media/'master.m4a',dest/'captioned.mp4',dest/'clean.mp4')),
            'Paired AAC differs from the accepted master')
    require(sha(qa/'decoded.json')==pin,'Decoded receipt changed')
    meta = dict(n=130,decoded=pin,encoded=proof['encoded'],plan=PLAN,voice=job['voice'],
                audit=job['audit'],frames=job['frames'],samples48=job['samples48'],
                pcmSha=job['pcmSha'],files=proof['files'],aac=levels['aac'],packets=packets,
                inputs=sha(qa/'inputs.json'),levelsSha=sha(qa/'levels.json'),
                runner=sha(blind.RUNNER),python=sha(blind.PYTHON),model=str(blind.speech.model),
                driver=sha(Path(__file__)),sources=SOURCE)
    return job,pcm,meta


def decode(file,n):
    """Keep the entire 48 kHz speech clock. Discard only AAC final-packet padding."""
    blocks = []
    pos = 0
    with av.open(str(file)) as media:
        stream, = media.streams.audio
        require(stream.codec_context.name=='aac' and stream.codec_context.sample_rate==RATE
                and len(stream.layout.channels)==2 and
                abs(stream.duration*stream.time_base-Fraction(n,RATE))<Fraction(1,1000),
                'Unexpected AAC duration or layout')
        for f in media.decode(stream):
            x = f.to_ndarray()
            require(f.pts is not None and f.pts*f.time_base==Fraction(pos,RATE)
                    and 0<f.samples<=1024 and x.shape==(2,f.samples)
                    and np.isfinite(x).all(), 'Missing or displaced AAC sample')
            blocks.append(x.mean(axis=0,dtype=np.float64))
            pos += f.samples
    require(0<=pos-n<1024,'Lost native samples or extra AAC frames')
    mono = np.rint(np.concatenate(blocks)[:n]*32768)
    require(np.max(np.abs(mono))<32767,'Decoded AAC clips')
    return for_asr(mono.astype('<i2').tobytes()),pos


def spans(job):
    """Each blind passage includes its real lead and tail, with no frame quantization."""
    out = []
    at = 0
    cues = job['cues']
    require([c['id'] for c in cues]==LINES,'Missing lines')
    for i,(ident,shot) in enumerate(zip(IDS,job['shots'],strict=True),1):
        end = shot['end48']
        lines = [c for c in cues if c['take']==ident]
        require(shot['id']==ident and shot['start48']==at<end and end%2==0 and lines
                and shot['cues']==[c['id'] for c in lines] and
                all(c['shot']==shot['shot'] and at<=c['start48']<c['end48']<=end for c in lines),
                'Invalid shot or cue clock')
        out.append(dict(id=i,scene=f'm{i:03}',take=ident,shot=shot['shot'],cues=shot['cues'],
                        frames=[shot['start'],shot['start']+shot['count']],
                        startSample=at//2,endSample=end//2,samples=(end-at)//2))
        at = end
    require(at==job['samples48'] and [i for r in out for i in r['cues']]==LINES,'Incomplete audio')
    return out


def wav(path,data,create):
    canonical(path)
    if create:
        with path.open('xb') as dst,wave.open(dst,'wb') as w:
            w.setparams((1,2,blind.RATE,0,'NONE','not compressed'))
            w.writeframes(data)
    pin = sha(path)
    require(blind.pcm(path,pin,len(data)//2,blind.RATE)==data,'Changed mixed audio')
    return pin


def measure(job,pcm,data):
    speech,mixed = [np.frombuffer(buf,'<i2').astype('float64')/32768 for buf in (for_asr(pcm),data)]
    require(len(speech)==len(mixed)==job['samples48']//2,'Downmix clock')
    rows = spans(job)
    corr = compare_speech(mixed,speech,rows)
    readings,review,joins = [],[],[]
    for r in rows:
        i,a,b = r['id'],r['startSample'],r['endSample']
        r.update(mix103.levels(speech,mixed,a,b))
        values,low = windows(i,speech[a:b],speech,mixed,a)
        # Apply the same local 6 dB / five-hop rule to the decoded mix itself.
        _,mixed_low = windows(i,mixed[a:b],mixed,mixed,a)
        readings.append(dict(take=r['take'],windows=values))
        review.extend(dict(layer=layer,take=r['take'],start=start,stop=stop)
                      for layer,items in [('voice',low),('mix',mixed_low)] for _,start,stop in items)
        if i>1:
            prior = rows[i-2]
            db = round(r['activeDb']-prior['activeDb'],3)
            joins.append(dict(before=prior['take'],after=r['take'],cue=r['cues'][0],
                              sample48=a*2,sec=a/blind.RATE,db=db,flag=abs(db)>=3))
    return rows,dict(rawTimeBase=blind.RATE,frameMs=400,hopMs=100,readings=readings,
                     review=review,joins=joins,downmix=corr)


def recognition(job,r,summary,raw):
    ac = summary['acousticChecks']
    require(summary['scene']==raw['scene']==r['scene'] and summary['expected']==''
            and summary['recognized']==raw['text'] and isinstance(raw['words'],list)
            and summary['audio_sha256']==raw['audio_sha256']==r['audio']
            and ac['sampleRate']==blind.RATE and round(ac['duration']*blind.RATE)==r['samples']
            and type(ac['endingHeuristicPassed']) is bool, 'Changed blind result')
    lines = [job['cues'][i-1] for i in r['cues']]
    expected = ' '.join(c['ko'].strip() for c in lines)
    scene = dict(shot=r['shot'],text=expected,cues=lines)
    holds = []
    try:
        matches,words = blind.align(scene,raw,r['samples'])
    except (KeyError,ValueError,TypeError,OverflowError) as exc:
        matches,words = [],[]
        holds.append(str(exc))
    gaps = [dict(afterWord=i,samples48=2*(b[1]-a[2])) for i,(a,b) in enumerate(zip(words,words[1:]))
            if b[1]-a[2]>blind.RATE*blind.LONGEST]
    if gaps:
        holds.append('longWordGap')
    if not ac['endingHeuristicPassed']:
        holds.append('tail')
    if r['voiceOverResidual']<=0:
        holds.append('voiceBelowResidual')
    for match,line in zip(matches,lines):
        for k in ('start48','end48'):
            match[k] += r['startSample']*2
        match['delta48'] = [match[k]-line[k] for k in ('start48','end48')]
    return dict(r,text=raw['text'],expected=expected,same=blind.speech.clean(raw['text'])==
                blind.speech.clean(expected),matches=matches,holds=holds,longGaps=gaps,
                tailOk=ac['endingHeuristicPassed'])


def report(root,job,meta,monitor,records,stats):
    info = read(canonical(root/'mix.asr-review.json'))
    require(info['complete'] is True and info['sceneCount']==len(records)==21,'Incomplete mix ASR')
    files = {name:sha(canonical(root/name)) for name in
             ('input.json','job.json','mix.asr-review.json','mix.asr-review.txt')}
    full = []
    for r,summary in zip(records,info['scenes'],strict=True):
        path = canonical(root/'asr'/(r['scene']+'.json'))
        files[path.relative_to(root).as_posix()] = sha(path)
        full.append(recognition(job,r,summary,read(path)))
    check = {r['take'] for r in full if r['holds']} | {v['take'] for v in stats['review']}
    for join in stats['joins']:
        if join['flag']:
            check.update([join['before'],join['after']])
    mapped = [c['id'] for r in full for c in r['matches']]
    review = [i for r in full if r['take'] in check for i in r['cues']]
    return dict(n=130,monitor=monitor,frames=job['frames'],samples48=job['samples48'],
                plan=PLAN,voice=job['voice'],voiceAudit=job['audit'],decoded=meta['decoded'],
                files=files,records=full,manifest=meta['manifest'],runner=meta['runner'],
                model=meta['model'],mapped=mapped,allBoundaries=mapped==LINES,listenAgain=review,
                levels=stats,automatic=True,humanListening=False,humanApproved=False,
                localReviewOnly=True,accepted=False)


def ownership(g,token):
    blind.voice.scope()
    lease = read(g.LEASE)
    require(lease['phase']=='asr' and lease['token']==token and
            all(g.ours(r) and r['pid']==os.getpid() and g.alive(r)
                for r in (lease,read(blind.voice.WORKER))) and
            not any(p!=blind.voice.WORKER for p in W.glob('*worker.json')) and
            not (W/'remaining98.stop').exists() and not any(W.glob('*-wait.json')) and
            not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(),'Worker, stop or editor changed')
    for path in W.glob('*-session.json'):
        s = read(path)
        require(g.ours(s) and not g.alive(s) and not g.alive(s.get('child')), 'Session active')


def fresh(qa,root,manifest):
    require(not any(p.exists() for p in (root,manifest,qa/'listen-24k.wav',qa/'listening-source.json'))
            and not any(ROOT.glob('edition-*/mix-readback'))
            and not any(manifest.parent.glob('130-final-*.json')), 'Inspect existing review before launch')


def process(pin,paths,lease=None):
    qa,dest,media,root,manifest = paths
    create = lease is not None
    job,pcm,pins = inputs(pin,qa,dest,media)
    data,count = decode(dest/'captioned.mp4',job['samples48'])
    records,stats = measure(job,pcm,data)
    script,cfg = mix103.blind(root,range(1,22))
    source = canonical(qa/'listening-source.json')
    wavfile = qa/'listen-24k.wav'
    if create:
        ownership(*lease)
        fresh(qa,root,manifest)
        root.mkdir()
        (root/'chunks').mkdir()
        save(root/'input.json',script)
        save(manifest,cfg)
    monitor = dict(aac=pins['aac'],file=pins['files']['captioned.mp4'],decoded=pin,
                   pcm=wav(wavfile,data,create),pcmBytes=digest(data),source=pins['driver'],
                   decodedSamples48=count,samples48=job['samples48'],rate=blind.RATE)
    for r in records:
        packet = data[2*r['startSample']:2*r['endSample']]
        r['audio'] = wav(root/'chunks'/(r['scene']+'-scene.wav'),packet,create)
    meta = dict(pins,manifest=sha(manifest),script=sha(root/'input.json'),monitor=monitor,
                chunks={r['scene']:r['audio'] for r in records})
    jobfile = canonical(root/'job.json')
    if create:
        save(source,monitor)
        save(jobfile,meta)

    def check():
        require(read(manifest)==cfg and read(canonical(root/'input.json'))==script
                and read(source)==monitor and read(jobfile)==meta and sha(manifest)==meta['manifest']
                and sha(root/'input.json')==meta['script'] and sha(wavfile)==monitor['pcm']
                and all(sha(canonical(root/'chunks'/(s+'-scene.wav')))==h
                        for s,h in meta['chunks'].items()), 'Blind manifest or audio changed')

    check()
    if create:
        g,token = lease
        require(inputs(pin,qa,dest,media)[-1]==pins and not (root/'asr').exists()
                and not any(root.glob('mix.asr-*')) and not (root/'audit.json').exists(),
                'Inputs changed or ASR already started')
        ownership(g,token)
        require(not g.busy_reason(own_token=token) and approved.headroom()[0]>=9216, 'ASR busy')
        check()
        subprocess.run([blind.PYTHON,'-B','-u','-X','utf8',blind.RUNNER,'--project',P.name,
                        '--manifest',manifest.relative_to(R),'--device','cuda','--model',blind.speech.model],
                       cwd=R,env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1'),
                       creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        ownership(g,token)
        require(inputs(pin,qa,dest,media)[-1]==pins,'Pair changed during readback')
        check()
    out = report(root,job,meta,monitor,records,stats)
    target = canonical(root/'audit.json')
    if create:
        save(target,out)
    require(read(target)==out,'Changed mixed readback')
    return out


def run(pin,start=False):
    paths = locations(pin)
    qa,_,_,root,manifest = paths
    target = canonical(root/'audit.json')
    if target.is_file():
        out = process(pin,paths)
    else:
        require(start,'No complete audit to recheck')
        fresh(qa,root,manifest)
        blind.voice.scope()
        g = guard()
        blind.voice.field.idle(g)
        require(approved.headroom()[0]>=9216,'ASR needs 9 GiB')
        with reserve('asr'):
            token = read(g.LEASE)['token']
            ownership(g,token)
            fresh(qa,root,manifest)
            out = process(pin,paths,(g,token))
    print(target,sha(target),'mapped',len(out['mapped']),'listen again',out['listenAgain'])
    return 3 if out['listenAgain'] or not out['allBoundaries'] else 0


if __name__=='__main__':
    if len(sys.argv)==1:
        for p in ROOT.glob('edition-*/decoded.json'):
            print(p,sha(canonical(p)),'started',(p.parent/'mix-readback').exists(),
                  'audit',(p.parent/'mix-readback/audit.json').is_file())
    elif len(sys.argv)==3 and sys.argv[1] in ('--mix','--check'):
        sys.exit(run(sys.argv[2],sys.argv[1]=='--mix'))
    else:
        raise SystemExit('Inspect first, then --mix or --check with the decoded.json SHA-256')
