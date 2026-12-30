"""Skribbl 118. Recheck the eighteen unaltered takes, measured pauses and listening record."""
from copy import deepcopy
import numpy as np
from clock130 import digest, native, require
from heard130 import encode
import readback117_118 as checked
from series import P, A, read, sha

blind = checked._reader
LISTEN = P/'trials/118-selected-listen-v1.json'
PIN = 'd75b4aa47920aa586052c095b66a9344b72425d92a2e6e0e7a3f3503dcbdfd1b'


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
        require((abs(prev[1]-l/100)<.36 and abs(nxt[0]-r/100)<.62)
                and prev[0]<l/100<r/100<nxt[1] and max(quiet)<=-39 and min(quiet)<-49
                and max(db[l-12:l])>-37 and max(db[r:r+12])>-37, f'Recheck pause {i}/{k}')
        breaks.append(dict(afterWord=k,old=[prev[1],nxt[0]],end48=l*480,start48=r*480,
                           peakWindowDb=round(float(max(quiet)),2),medianDb=round(float(np.median(quiet)),2)))
        prev[1] = l/100
        nxt[0] = r/100
    return dict(raw,words=words,text=' '.join(t['text'].strip() for t in words)),breaks


def selection():
    n,pin = 118,PIN
    require(sha(LISTEN)==pin,'Changed listening notes')
    note = read(LISTEN)
    source = A/'118/vox-7807a0e612bdb004'
    require(note['acceptedRaw'] and note['fullRawListening'] and len(note['comments'])==18
            and note['localReviewOnly'] and not note['humanApproved'],'Review raw assembly')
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
    require(len(entries)==18 and audit['jobSha']==note['job'] and
            all(x['clip']==0 for x in audit['items']), 'Review the eighteen take identities')
    require(list(entries)==[s['id'] for s in doc['scenes']] and len(comments)==len(entries),'Different take ids')
    edits,files,rows,played={},{},[],[]
    for i,s in enumerate(doc['scenes'],1):
        k=s['id']
        root,row,check,original=entries[k]
        path=root/'asr/asr'/(k+'.json')
        raw=read(path)
        require((original==sha(path)) and raw['scene']==check['scene']==row['id']==k and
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
            holds=['channelReadback'] if k in voice['needsReview'] else [],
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
