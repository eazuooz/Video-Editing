"""Reassemble verified CS2 takes at native speed. No media generation or storage writes."""
from copy import deepcopy
import numpy as np
import heard130 as first
import pickup130 as pickup
from heard130 import encode, blind, clock, digest, require
from series import P, read, sha

SECOND=first.HOME.parent/'pickup-feba96eaaa45c339'
RESULT='871159e5fadedca16e76889772243c33d40480c675c9fadfeddc8e697516da26'
REPORT='d7ee1e041a69573a5ccac494811578cdb3d29fd442f32db3742a107b246e5275'
RAW={'s07':'8354e3def70951be4f0fca5d8501a840bd3e29c6eadb1a788e1af914800dc294',
     's09':'deefdefcdbe54b9141a0cf07816cb2cb8243bc5dde0b922d7417bc02121403d2'}
NOTES='accef0390ca86108d774ea7c068d4683e9af31e7f7423f5485eee2efb2fc2d0d'
JOIN_CHECKS={6:'7d0edba242411d696a30bf6d4d1cf072feb088acd894aa5f807c78f5fd51c792',
             8:'2102f1b145f9663054f08dfe23ebfff880d31be2e7d6cd2a7ce758d13640cb8f'}
DIGITS={'s07':[(7,'25번','스물다섯 번'),(10,'31번이에요','서른한 번이에요')],
        's09':[(5,'90cm','구십 센티미터')]}
# Real silence/breath boundaries in the new #09 question and second sentence.
BREAKS={'s09':[(4,199,250),(10,561,612)]}


def corrected(raw,pcm):
    k=raw['scene']
    word=deepcopy(raw['words'])
    changes=[]
    clean=blind.speech.clean
    require(clean(raw['text'])==''.join(clean(w['text']) for w in word),'Blind text not covered')
    for i,old,new in DIGITS[k]:
        require(clean(word[i]['text'])==old,'New digit spelling')
        word[i]['text']=new
    for i,l,r in BREAKS.get(k,[]):
        before=[word[i]['timestamp'][1],word[i+1]['timestamp'][0]]
        levels=np.frombuffer(pcm,dtype='<i2').astype(float).reshape(-1,480)/32768
        db=10*np.log10(np.maximum(1e-12,np.mean(levels**2,axis=1)))
        quiet=db[l:r]
        require(abs(l/100-before[0])<=.25 and abs(r/100-before[1])<=.35 and
                max(db[l-12:l])>-37 and max(db[r:r+12])>-37 and max(quiet)<=-37 and
                np.median(quiet)<-39 and min(quiet)<-49,'Unexpected sound at a reviewed breath')
        changes.append(dict(afterWord=i,old=before,end48=480*l,start48=480*r,
                       medianDb=round(float(np.median(quiet)),2),peakWindowDb=round(float(max(quiet)),2)))
        word[i]['timestamp'][1]=l/100
        word[i+1]['timestamp'][0]=r/100
    return dict(raw,words=word,text=' '.join(w['text'].strip() for w in word)),changes


def selected():
    report,edits,files=first.inspect()
    root=SECOND/'asr'
    require(digest(encode(report))==pickup.PIN and sha(pickup.NOTES)==NOTES and
            sha(SECOND/'result.json')==RESULT and sha(root/'voice.asr-review.json')==REPORT and
            sha(root/'job.json')=='0ca63161372a7f7679a0348b047b556cabee5a333bd79c7cc61178f42c0c1c1a',
            'Different recording or recognition results')
    doc=read(SECOND/'request.json')
    require(doc['study']==NOTES and doc['predecessor']==first.VOICE and doc['planSha']==clock.PLAN and
            doc['driver']==sha(P/'pickup130.py') and doc['scenes']==[
                s for s in read(first.HOME/'request.json')['scenes'] if s['id'] in RAW],
            'Changed pickup request')
    recent=pickup.input_check(read(root/'job.json')['input'],SECOND,doc)
    earlier=read(first.HOME/'result.json')
    recognition=read(root/'voice.asr-review.json')
    require(recognition['complete'] and recognition['sceneCount']==2 and
            read(root/'job.json')['voice']==RESULT and not recent['needsReview'],'Missing recognition')
    choices=earlier['items']
    for s,rec,item in zip(doc['scenes'],recent['items'],recognition['scenes'],strict=True):
        k=s['id']
        path=root/'asr'/(k+'.json')
        raw=read(path)
        check=item['acousticChecks']
        require(sha(path)==RAW[k] and k==rec['id']==raw['scene']==item['scene']
                and item['expected']=='' and raw['text']==item['recognized']
                and raw['audio_sha256']==rec['asrSha']==item['audio_sha256']
                and check['sampleRate']==24000 and round(check['duration']*24000)==rec['asrSamples'],
                'Unverified new take')
        j=clock.IDS.index(k)
        choices[j]=rec
        files[k]=(SECOND/rec['file']).read_bytes()
        samples=clock.native(files[k],rec)
        parsed,changes=corrected(raw,samples)
        edits[k]=encode(parsed)
        cues,words=blind.align(s,parsed,rec['asrSamples'])
        sound=blind.speech.flags(SECOND/rec['asrFile'],parsed)
        require(not sound.pop('overlapsOrInvalid'),'Uncertain ASR')
        report['items'][j]=dict(id=k,shot=s['shot'],samples48=rec['samples'],expected=s['text'],
            blindAsrSha=RAW[k],blindText=raw['text'],breaks=changes,asrSha=digest(edits[k]),
            recognized=parsed['text'],cues=cues,drops=blind.drops(samples,words),tailOk=check['endingHeuristicPassed'],
            longGaps=[dict(afterWord=i,gap48=2*(b[1]-a[2])) for i,(a,b) in enumerate(zip(words,words[1:]))
                      if 2*(b[1]-a[2])>31200],**sound)
    selected_voice=dict(n=130,items=choices,nativeRate=48000,asrRate=24000,
          needsReview=[k for k in earlier['needsReview'] if k not in RAW],
          origins={k:RESULT if k in RAW else first.VOICE for k in clock.IDS})
    for row in report['items']:
        row['holds']=['channelReadback'] if row['id'] in selected_voice['needsReview'] else []
    report['joins']=blind.compare(report['items'])
    report['mapped']=[c['id'] for r in report['items'] for c in r['cues']]
    report['firstWordChanges']=report.pop('wordChanges')
    report.update(voice=digest(encode(selected_voice)),secondReport=REPORT,secondWordChanges=DIGITS,
            allBoundaries=report['mapped']==clock.LINES,needsReview=[r['id'] for r in report['items'] if r['holds']],
            joinHolds=[j['after'] for j in report['joins'] if j['holds']])
    return selected_voice,report,edits,files


def build():
    voice,report,edits,files=selected()
    pcm=[clock.native(files[item['id']],item) for item in voice['items']]
    for n,pin in JOIN_CHECKS.items():
        sample=b''.join(pcm[i-1][-115200:]+pcm[i][:86400] for i in [n,n+1])
        require(digest(sample)==pin,'Different transition than heard')
    notes=read(pickup.NOTES)
    reviewed={'s02':'tail','s03':'channelReadback','s08':'tail','s11':'tail','s16':'tail','s18':'tail'}
    gate=dict(n=130,plan=clock.PLAN,voice=report['voice'],audit=digest(encode(report)),
              acceptedRaw=True,listened=True,reviewed=clock.LINES,holds=[],firstListen=NOTES,
              joins={str(k):v for k,v in JOIN_CHECKS.items()},humanApproved=False,
              pickups={'s07':'누르면요의 요와 서른한 번이에요가 들리고 다음 문장 누른 곳과 구분됩니다.',
                       's09':'질문과 구십 센티미터 사이의 호흡을 분리했습니다. 빗나가요의 요가 다음 문장 앞에서 들립니다.'},
              resolutions=[dict(shot=k,flag=flag,verified=True,evidence=notes['comments'][k]) for k,flag in reviewed.items()])
    return clock.build((P/'plans/130.json').read_bytes(),encode(voice),encode(report),edits,files,gate)


if __name__=='__main__':
    job,rows,pcm=build()
    print(job['frames'],job['samples48'],job['pcmSha'],job['gameFrames'],job['poseCount'])
