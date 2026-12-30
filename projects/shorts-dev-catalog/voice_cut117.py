"""Forza original takes and two replacements, including independently listened word boundaries."""
from copy import deepcopy

import numpy as np
from clock130 import digest, native, require
from heard130 import encode
import pickup117
import screen_pickup117
from series import P, read, sha

blind = pickup117.blind
LISTEN = P/'trials/117-selected-listen-v1.json'
PIN = 'fd4338b790d57803e10bfb7f0449a3504ab9e481a50952e552358108464089cb'


def adjust(note,i,raw,pcm):
    words = deepcopy(raw['words'])
    clean = blind.speech.clean
    require(''.join(clean(t['text']) for t in words)==clean(raw['text']), 'Changed transcript')
    for k,old,new in note['heard'].get(str(i),[]):
        require(clean(words[k]['text'])==clean(old),f'Changed word {i}/{k}')
        words[k]['text'] = new
    x = np.frombuffer(pcm,'<i2').astype(float).reshape(-1,480)/32768
    db = 10*np.log10(np.maximum(1e-12,np.mean(x*x,axis=1)))
    breaks = []
    for k,l,r in note['pauses10ms'].get(str(i),[]):
        prev,nxt = words[k]['timestamp'],words[k+1]['timestamp']
        quiet = db[l:r]
        # Whisper assigned the full gap to 찍었는데 and dropped the 요 in 달리면요.
        heard = (i,k,l,r) in ((2,3,142,170),(10,4,205,242))
        require((heard or (abs(prev[1]-l/100)<.36 and abs(nxt[0]-r/100)<.62))
                and prev[0]<l/100<r/100<nxt[1] and max(quiet)<=-39 and min(quiet)<-49
                and max(db[l-12:l])>-37 and max(db[r:r+12])>-37, f'Recheck pause {i}/{k}')
        breaks.append(dict(afterWord=k,old=[prev[1],nxt[0]],end48=l*480,start48=r*480,
                           peakWindowDb=round(float(max(quiet)),2),medianDb=round(float(np.median(quiet)),2)))
        prev[1] = l/100
        nxt[0] = r/100
    return dict(raw,words=words,text=' '.join(t['text'].strip() for t in words)),breaks


def selection():
    n,pin = 117,PIN
    require(sha(LISTEN)==pin,'Changed listening notes')
    note = read(LISTEN)
    source = pickup117.ORIGINAL
    require(note['acceptedRaw'] and note['fullRawListening'] and sha(pickup117.NOTES)==note['firstListen']
            and sha(screen_pickup117.NOTES)==note['secondListen'],'Recheck the approved raw assembly')
    doc=read(source/'request.json')
    plan=P/f'plans/{n}.json'
    require(sha(plan)==doc['planSha'] and doc['n']==note['n']==n and
            [c for s in doc['scenes'] for c in s['cues']]==read(plan)['lines'] and
            sha(source/'result.json')==note['voice'] and sha(source/'asr/audit.json')==note['audit'] and
            sha(source/'asr/job.json')==note['job'],'Different source')
    voice=read(source/'result.json')
    audit=read(source/'asr/audit.json')
    require(voice['inputSha']==sha(source/'request.json') and voice['takesSha']==sha(source/'native/takes.json')
            and sha(source/'asr/voice.asr-review.json')==audit['reportSha'] and
            audit['voice']==note['voice'] and audit['plan']==sha(plan),'Unbound voice')
    entries={r['id']:(source,r,check,a['asrSha']) for r,check,a in zip(
        voice['items'],read(source/'asr/voice.asr-review.json')['scenes'],audit['items'],strict=True)}
    comments=note['comments']
    for k,pickup,prefix in [('s12',screen_pickup117,'screen-'),('s16',pickup117,'pickup-')]:
        rec = note['selected'][k]
        folder = source.parent/(prefix+rec['key'][:16])
        require(sha(folder/'result.json')==rec['result'] and sha(folder/'asr/job.json')==rec['job']
                and sha(folder/'asr/voice.asr-review.json')==rec['report']
                and sha(folder/'native/takes.json')==rec['book'],f'Changed {k} alternate')
        req = read(folder/'request.json')
        result = pickup.input_check(rec['key'],folder,req)
        require(not result['needsReview'] and req['planSha']==note['plan'] and
                all(s==doc['scenes'][int(s['id'][1:])-1] for s in req['scenes']), 'Check replacement script')
        (r,check), = [(r,c) for r,c in zip(result['items'],read(folder/'asr/voice.asr-review.json')['scenes'],
                                          strict=True) if r['id']==k]
        entries[k] = folder,r,check,note['firstSourceSHA'][k]
    require(list(entries)==[s['id'] for s in doc['scenes']] and len(comments)==len(entries),'Different take ids')
    edits,files,rows,played={},{},[],[]
    for i,s in enumerate(doc['scenes'],1):
        k=s['id']
        root,row,check,original=entries[k]
        path=root/'asr/asr'/(k+'.json')
        raw=read(path)
        require((original is None or original==sha(path)) and raw['scene']==check['scene']==row['id']==k and
                raw['text']==check['recognized'] and check['expected']=='' and
                raw['audio_sha256']==check['audio_sha256']==row['asrSha'] and row['shot']==s['shot'] and
                row['file']==f'native/{k}.wav' and row['asrFile']==f'asr/chunks/{k}-scene.wav','ASR scope')
        files[k]=(root/row['file']).read_bytes()
        pcm=native(files[k],row)
        wav=root/row['asrFile']
        played.append(blind.pcm(wav,row['asrSha'],row['asrSamples'],24000))
        require(blind.voice.for_asr(pcm)==played[-1],'Changed listening copy')
        corrected,breaks=adjust(note,i,raw,pcm)
        edits[k]=encode(corrected)
        cues,words=blind.align(s,corrected,row['asrSamples'])
        stats=blind.speech.flags(wav,corrected)
        require(not stats.pop('overlapsOrInvalid'),f'Word timing {i}')
        rows.append(dict(id=k,shot=s['shot'],samples48=row['samples'],expected=s['text'],breaks=breaks,
            blindAsrSha=sha(path),blindText=raw['text'],recognized=corrected['text'],asrSha=digest(edits[k]),
            cues=cues,tailOk=check['acousticChecks']['endingHeuristicPassed'],drops=blind.drops(pcm,words),
            holds=['channelReadback'] if k in voice['needsReview'] and root==source else [],
            longGaps=[dict(afterWord=j,gap48=2*(b[1]-a[2])) for j,(a,b) in enumerate(zip(words,words[1:]))
                      if 2*(b[1]-a[2])>31200],**stats))
    data=b''.join(played)
    stop=0
    for span in note['windows']:
        a,b=span['start'],span['end']
        require(0<=a<=stop and a<b<=len(data)//2 and digest(data[2*a:2*b])==span['sha256'],'Listen again')
        stop=max(stop,b)
    require(stop*2==len(data),'Missing ending')
    joins=blind.compare(rows)
    report=dict(n=n,plan=sha(plan),items=rows,joins=joins,listen=pin,wordChanges=note['heard'],
                mapped=[c['id'] for a in rows for c in a['cues']])
    chosen=dict(n=n,items=[a[1] for a in entries.values()],origins={k:sha(a[0]/'result.json') for k,a in entries.items()})
    gate=dict(n=n,plan=sha(plan),voice=digest(encode(chosen)),audit=digest(encode(report)),reviewed=report['mapped'],
              acceptedRaw=False,listened=True,holds=[],resolutions=[],humanApproved=False,listen=pin)
    for i,(a,explanation) in enumerate(zip(rows,comments,strict=True),1):
        for flag in a['holds']:
            if a['id'] in note['reviewedFlags'].get(flag,[]):
                gate['resolutions'].append(dict(shot=a['id'],flag=flag,evidence=explanation,verified=True))
            else:
                gate['holds'].append([a['id'],flag])
    gate['holds'].extend([j['after'],j['holds']] for j in joins if j['holds'])
    require(report['mapped']==list(range(1,len(read(plan)['lines'])+1)),'Missing cue')
    require(note['joins']==joins and note['allCueIds']==report['mapped']
            and all(note['firstSourceSHA'][a['id']]==a['blindAsrSha'] for a in rows)
            and note['samples48']==len(data) and note['pcmSha']==digest(b''.join(
                native(files[k],r) for k,(_,r,_,_) in entries.items())), 'Changed selected audio or joins')
    gate['acceptedRaw']=not gate['holds']
    return chosen,report,edits,files,gate
