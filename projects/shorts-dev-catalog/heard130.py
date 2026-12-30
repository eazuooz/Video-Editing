"""Measured listening corrections for the specific first CS2 recording.

The stored recognizer output and all native WAVs remain untouched. A corrected
word list lives alongside the original in the edit evidence. Only this list
is used for captions. There is no fuzzy matching, interpolation or text hint.
"""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import clock130 as clock
import readback130 as blind
from series import A, P, read, sha
from clock130 import require, digest

HOME=A/'130/vox-f02e7adf1b282c2e'
VOICE='d8cdccadeb496d87645d41febcc46165b566fdbf3d550d4f5eb98c6c193ca1ff'
AUDIT='11898adb9663f0b4f34a7d12d0fac15b6b43d97584f8d5628b56eca6532276a5'
JOB='044c66f3daafefc598cde00791a84b2b70d4f911da6bd5dde8714dc870ff7d36'
# Source word number, recognizer text and its heard reading. Punctuation and
# spacing are immaterial. Words joined by the recognizer stay in one unit.
WORDS={
 1:[(2,'2에서','투에서')],
 3:[(2,'1초를','일 초를'),(3,'60칸으로','예순 칸으로'),(4,'나누어요','나눠요'),
    (6,'3칸마다','세 칸마다'),(9,'4개','내게'),(11,'3칸','세 칸')],
 4:[(5,'12번','열두 번'),(7,'8번은','여덟 번은')],
 5:[(1,'3칸을','세 칸을'),(13,'10cm씩','십 센티미터씩')],
 6:[(0,'24번과','스물네 번과'),(1,'27번','스물일곱 번'),(8,'25번이죠','스물다섯 번이죠')],
 7:[(3,'누르면','누르면요'),(7,'25번','스물다섯 번'),(10,'31번이에요','서른한 번이에요')],
 8:[(6,'3칸이','세 칸이'),(9,'34번에','서른네 번에')],
 9:[(5,'90cm','구십 센티미터'),(14,'빛','빗')],
 10:[(5,'서버의','서버에'),(11,'25번을','스물다섯 번을')],
 13:[(8,'33번에','서른세 번에')],
 14:[(4,'34번','서른네 번'),(8,'25번으로','스물다섯 번으로')],
 15:[(9,'24번에','스물네 번에')],
 16:[(8,'24번','스물네 번')],
 17:[(4,'12칸','열두 칸')],
 18:[(0,'38번에','서른여덟 번에'),(5,'26번이에요','스물여섯 번이에요'),(6,'25번은','스물다섯 번은')]
}
# Word before the break, previous spoken release and next onset, in 10 ms
# windows from the unaltered PCM. Re-listened pauses include inhalations.
PAUSES={
 4:[(6,309,323)],5:[(3,164,204),(10,407,448)],6:[(2,226,245),(5,410,430)],
 7:[(3,190,224)],8:[(4,211,239),(8,346,358)],9:[(4,186,260),(10,576,593)],
 10:[(7,408,445)],11:[(3,136,152)],12:[(3,143,170)],
 15:[(4,187,214),(8,340,352)],19:[(8,355,366)],20:[(7,406,435)]}


def encode(doc):
    return (json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()


def inspect_words(i, raw, pcm):
    w = deepcopy(raw['words'])
    clean = blind.speech.clean
    require(''.join(clean(t['text']) for t in w)==clean(raw['text']), 'Untracked base words')
    for k,original,heard in WORDS.get(i,[]):
        require(clean(w[k]['text'])==original, f'Different word {i} / {k}')
        w[k]['text']=heard
    envelope = np.frombuffer(pcm,dtype='<i2').astype(float).reshape(-1,480)/32768
    levels = 10*np.log10(np.maximum(1e-12,np.mean(envelope**2,axis=1)))
    results = []
    for j,left,right in PAUSES.get(i,[]):
        e,s = w[j]['timestamp'][1],w[j+1]['timestamp'][0]
        # The question ending in take 7 belongs to the word before a pause.
        # ASR assigns the vowel and the pause to the next word at 1.60 s.
        question = (i,j,e,s,left,right)==(7,3,1.60,1.60,190,224)
        require(left<right and abs(e-left/100)<.36 and (abs(s-right/100)<.62 or question),
                'Changed recognition window')
        quiet = levels[left:right]
        require(max(levels[left-12:left])>-37 and max(levels[right:right+12])>-37
                and np.median(quiet)<-39 and min(quiet)<-49, f'Check the measured pause {i}/{j}')
        results.append(dict(afterWord=j,old=[e,s],end48=left*480,start48=right*480,
                            medianDb=round(float(np.median(quiet)),2),peakWindowDb=round(float(max(quiet)),2)))
        w[j]['timestamp'][1]=left/100
        w[j+1]['timestamp'][0]=right/100
    return dict(raw,words=w,text=' '.join(x['text'].strip() for x in w)),results


def inspect():
    root = HOME/'asr'
    require(sha(HOME/'result.json')==VOICE and sha(root/'audit.json')==AUDIT
            and sha(root/'job.json')==JOB and sha(blind.voice.PLAN)==clock.PLAN,'Wrong blind pass')
    result = read(HOME/'result.json')
    request = read(HOME/'request.json')
    raw_audit = read(root/'audit.json')
    require(result['inputSha']==sha(HOME/'request.json') and request['planSha']==clock.PLAN and
            request['scenes']==blind.voice.paragraphs(read(blind.voice.PLAN)['lines']) and
            result['takesSha']==sha(HOME/'native/takes.json') and raw_audit['voice']==VOICE
            and raw_audit['reportSha']==sha(root/'voice.asr-review.json'),'Blind evidence changed')
    report = deepcopy(raw_audit)
    report.update(originalBlindAudit=AUDIT, correctionSource=sha(Path(__file__)),wordChanges={str(i):[list(x) for x in l] for i,l in WORDS.items()})
    edits,files = {},{}
    for i,(row,scene,r) in enumerate(zip(report['items'],request['scenes'],result['items'],strict=True),1):
        k = scene['id']
        path = root/'asr'/(k+'.json')
        require(row['id']==k==r['id'] and row['asrSha']==sha(path)
                and row['recognized']==read(path)['text'] and read(path)['audio_sha256']==r['asrSha'],
                'Blind alignment changed')
        pcm=blind.pcm(HOME/r['file'],r['sha256'],r['samples'],48000)
        files[k]=(HOME/r['file']).read_bytes()
        require(blind.voice.for_asr(pcm)==blind.pcm(HOME/r['asrFile'],r['asrSha'],r['asrSamples'],24000),
                'Wrong analysis copy')
        raw=read(path)
        parsed,pauses=inspect_words(i,raw,pcm)
        mapped,words=blind.align(scene,parsed,r['asrSamples'])
        edits[k]=encode(parsed)
        gaps=[dict(afterWord=j,gap48=2*(b[1]-a[2])) for j,(a,b) in enumerate(zip(words,words[1:]))
              if 2*(b[1]-a[2])>31200]
        measurement=blind.speech.flags(HOME/r['asrFile'],parsed)
        require(measurement.pop('overlapsOrInvalid')==[] and
                all(row[name]==v for name,v in measurement.items()), 'Recheck speech metrics')
        basis=[(blind.speech.clean(x['text']),*map(blind.sample,x['timestamp'])) for x in raw['words']]
        row.update(blindAsrSha=row['asrSha'],blindText=row['recognized'],blindHolds=row['holds'],
                   blindWindowFlags=blind.drops(pcm,basis),breaks=pauses,asrSha=digest(edits[k]),
                   recognized=parsed['text'],cues=mapped,longGaps=gaps,drops=blind.drops(pcm,words),
                   holds=['channelReadback'] if k in result['needsReview'] else [])
    require(blind.compare(report['items'])==report['joins'],'Changed adjacent levels')
    report['needsReview']=[r['id'] for r in report['items'] if r['holds']]
    report['mapped']=[c['id'] for r in report['items'] for c in r['cues']]
    report['allBoundaries']=report['mapped']==clock.LINES
    return report,edits,files


if __name__=='__main__':
    result,_,_=inspect()
    print('Measured cues',len(result['mapped']),digest(encode(result)))
    for row in result['items']:
        if row['holds'] or row['blindWindowFlags']:
            print(row['id'],row['holds'],row['longGaps'],row['drops'])
