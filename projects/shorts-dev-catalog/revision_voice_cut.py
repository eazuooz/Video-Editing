"""Use the two listened recordings. Corrections concern ASR labels and breaths only."""
from copy import deepcopy
import numpy as np
from clock130 import require, digest, native
from heard130 import encode
from series import A, P, read, sha
import revised_readback as blind
import pickup115
import pickup116

# These corrections belong only to the exact recordings and blind reports below.
PROOF = {
    115: ('vox-e02c4f94bbc0e265','115-selected-listen-v1','26391f2c9909ca059816aaee4dc68e652b6a1e1a636b202da85f273926d0cb30'),
    116: ('vox-39053dcac89c690e','116-selected-listen-v1','cabac4ee82f8c607167e09099b724fbc2ece0f0624cf35d03cd1517823804195')}
HEARD={
 115:{4:[(1,'3칸을','세 칸을')],
      5:[(4,'4알','네 알'),(7,'4방울을','네 방울을'),(12,'1알은','한 알은'),
         (16,'4방울은','네 방울은'),(17,'바닥의','바닥에')],
      8:[(4,'아래','알에')],10:[(11,'비워요','비어요')],11:[(10,'R을','알을')],12:[(0,'R은','알은')],
      13:[(8,'99칸','아흔아홉 칸'),(13,'9칸','아홉 칸')],14:[(11,'12칸이에요','열두 칸이에요')]},
 116:{2:[(0,'모형의','모형에'),(9,'자리에','자리의')],3:[(9,'4마디로','네 마디로')],
      5:[(5,'2m','이 미터'),(9,'1초에','일 초에'),(10,'2m씩','이 미터씩'),(13,'1초','일 초')],
      6:[(2,'2배로','두 배로'),(3,'올리면','올리면요')],7:[(1,'멈플까지','먼 풀까지')],
      8:[(2,'72개','일흔두 개'),(4,'입마다','잎마다'),(6,'10개로','열 개로'),
         (9,'CPU가','씨피유가'),(16,'720개나','칠백스무 개나')],
      9:[(12,'맞는','맡는'),(15,'쉐이더예요','셰이더예요')],
      10:[(3,'64폭이에요','예순네 포기예요'),(4,'4구역이면','네 구역이면'),(5,'256폭이죠','이백쉰여섯 포기죠')],
      11:[(1,'구분','굽은'),(9,'4마디를','네 마디를')],13:[(8,'입','잎')],15:[(13,'휘저','휘죠')]}}
# After token, measured quiet onset, next spoken onset (10ms). No PCM cuts.
PAUSES={
 115:{2:[(7,287,329)],3:[(3,133,148)],4:[(7,277,293)],5:[(14,684,737)],6:[(4,227,269),(13,524,564)],
      7:[(6,306,351)],9:[(2,149,200)],10:[(6,277,324)],11:[(7,327,371)],
      12:[(2,119,154)],13:[(9,480,507),(13,708,762)],14:[(11,519,564),(16,733,774)],15:[(4,238,267)]},
 116:{2:[(13,561,594)],3:[(4,225,241),(6,364,405),(10,608,646),(19,1046,1092)],
      4:[(2,162,194),(7,479,512),(11,655,712)],5:[(2,123,164),(7,347,394)],
      6:[(3,185,243),(9,486,532),(13,755,788)],8:[(8,460,508)],9:[(15,577,627)],
      10:[(3,210,243)],11:[(11,483,532)],12:[(11,615,635)],14:[(4,218,270)],
      15:[(3,138,170),(7,330,370)]}}
RECHECK={115:{'tail':{1,4,7,13}},116:{'tail':{4,7,14},'channelReadback':{2,8,10}}}


def adjust(n,i,raw,pcm):
    words=deepcopy(raw['words'])
    clean=blind.speech.clean
    require(''.join(clean(t['text']) for t in words)==clean(raw['text']),'Changed transcript')
    for k,old,new in HEARD[n].get(i,[]):
        require(clean(words[k]['text'])==clean(old),f'Changed word {n}/{i}/{k}')
        words[k]['text']=new
    x=np.frombuffer(pcm,'<i2').astype(float).reshape(-1,480)/32768
    db=10*np.log10(np.maximum(1e-12,np.mean(x*x,axis=1)))
    breaks=[]
    for k,l,r in PAUSES[n].get(i,[]):
        prev,nxt=words[k]['timestamp'],words[k+1]['timestamp']
        quiet=db[l:r]
        # The lost 요 in 116/6 left most of the inter-sentence breath in 이번엔.
        recovered=(n,i,k,l,r)==(116,6,3,185,243)
        require(abs(prev[1]-l/100)<.36 and (abs(nxt[0]-r/100)<.62 or recovered)
                and max(db[l-12:l])>-37 and max(db[r:r+12])>-37 and
                np.median(quiet)<-39 and min(quiet)<-49,f'Recheck pause {i}/{k}')
        breaks.append(dict(afterWord=k,old=[prev[1],nxt[0]],end48=l*480,start48=r*480,
                           peakWindowDb=round(float(max(quiet)),2),medianDb=round(float(np.median(quiet)),2)))
        prev[1]=l/100
        nxt[0]=r/100
    return dict(raw,words=words,text=' '.join(t['text'].strip() for t in words)),breaks


def selection(n):
    leaf,name,pin=PROOF[n]
    source=A/str(n)/leaf
    file=P/f'trials/{name}.json'
    require(sha(file)==pin,'Different listen record')
    note=read(file)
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
    if note['pickups']:
        pickup=pickup115 if n==115 else pickup116
        rec=note['pickup']
        new=source.parent/('pickup-'+rec['key'][:16])
        require(sha(pickup.NOTES)==note['firstListen'] and sha(new/'result.json')==rec['result']
                and sha(new/'asr/voice.asr-review.json')==rec['report']
                and sha(new/'asr/job.json')==rec['job'],'Changed pickups')
        take=pickup.input_check(rec['key'],new,read(new/'request.json'))
        require(not take['needsReview'] and [r['id'] for r in take['items']]==note['pickups'],'Review takes')
        comments=read(pickup.NOTES)['comments']
        for r,check in zip(take['items'],read(new/'asr/voice.asr-review.json')['scenes'],strict=True):
            k=r['id']
            entries[k]=new,r,check,None
            comments[int(k[1:])-1]=note['comments'][k]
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
        corrected,breaks=adjust(n,i,raw,pcm)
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
    report=dict(n=n,plan=sha(plan),items=rows,joins=joins,listen=pin,wordChanges=HEARD[n],
                mapped=[c['id'] for a in rows for c in a['cues']])
    chosen=dict(n=n,items=[a[1] for a in entries.values()],origins={k:sha(a[0]/'result.json') for k,a in entries.items()})
    gate=dict(n=n,plan=sha(plan),voice=digest(encode(chosen)),audit=digest(encode(report)),reviewed=report['mapped'],
              acceptedRaw=False,listened=True,holds=[],resolutions=[],humanApproved=False,listen=pin)
    for i,(a,explanation) in enumerate(zip(rows,comments,strict=True),1):
        for flag in a['holds']:
            if i in RECHECK[n].get(flag,set()):
                gate['resolutions'].append(dict(shot=a['id'],flag=flag,evidence=explanation,verified=True))
            else:
                gate['holds'].append([a['id'],flag])
    gate['holds'].extend([j['after'],j['holds']] for j in joins if j['holds'])
    require(report['mapped']==list(range(1,len(read(plan)['lines'])+1)),'Missing cue')
    gate['acceptedRaw']=not gate['holds']
    return chosen,report,edits,files,gate
