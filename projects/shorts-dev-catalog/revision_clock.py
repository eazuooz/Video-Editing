"""Whole-word cue times, selected gameplay PTS and Unity sample clocks."""
from itertools import groupby
from importlib import import_module
from revision_voice_cut import selection, encode
from clock130 import boundaries, native, frame, digest, require
from readback130 import speech
from series import P, read, sha

START={115:{'G1':64842,'G2':13350,'G3':51994},
       116:{'G1':200492,'G2':206316,'G3':199315}}
VALUES={115:{39:'아흔아홉',40:'아홉'},116:{35:'이백쉰여섯'}}


def marker(c, words, phrase, offset):
    target=speech.clean(phrase)
    seq=words[c['firstWord']:c['afterWord']]
    text=''.join(t[0] for t in seq)
    require(target and text.count(target)==1,f'Check anchor {c["id"]} {target}')
    at=text.index(target)
    # Only use the outside edges of complete recognized words, including suffixes.
    start=0
    hits=[]
    for j,(word,a,b) in enumerate(seq,c['firstWord']):
        if start < at+len(target) and at < start+len(word):
            hits.append((j,word,a,b))
        start+=len(word)
    left=offset+2*hits[0][2]
    right=offset+2*hits[-1][3]
    require(c['start48']<=left<right<=c['end48'] and frame(left)<frame(right),'Invisible word')
    return dict(phrase=phrase,words=[h[1] for h in hits],firstWord=hits[0][0],afterWord=hits[-1][0]+1,
                start48=left,end48=right,frame=frame(left))


def sweep(n,c,focus,run):
    i=c['id']
    first=c['start']
    last=first+c['count']
    a=c['captionStart']
    b=c['captionEnd']-1
    mid=c['anchorFrame']
    lo,stop=run or (focus,focus+1)
    require(first<=a<=mid<=b<last and lo<=focus<stop,'Invalid sweep')
    hi=stop-1
    if n==116 and i in (19,21):
        # End at the right-hand peak, shown on the next card.
        require(last-stop>=mid,'Not enough time for the actual travel')
        return [max(0,f-(last-stop)) for f in range(first,last)]
    if n==116 and i==22:
        require(last-mid>=31,'Missing 4 m/s follow-through')
        return [min(60,30+max(0,f-mid)) for f in range(first,last)]
    out=[]
    for f in range(first,last):
        if f<mid:
            t=lo+(focus-lo)*max(f-a,0)//max(1,mid-a)
        else:
            t=focus+(hi-focus)*min(f-mid,b-mid)//max(1,b-mid)
        out.append(t)
    require(out[mid-first]==focus and len(out)==c['count'],'Missing cue event')
    return out


def build(n):
    voice,report,edits,files,gate=selection(n)
    require(gate['acceptedRaw'] and gate['listened'] and not gate['holds'],str(gate['holds']))
    path=P/f'plans/{n}.json'
    p=read(path)
    require(sha(path)==gate['plan'],'Changed plan')
    labels=import_module(f'labels{n}')
    shots,cues,pcm=[],[],[]
    offset=0
    for (name,block),item,audit in zip(groupby(p['lines'],key=lambda c:c['shot']),voice['items'],report['items'],strict=True):
        k=item['id']
        raw=native(files[k],item)
        pcm.append(raw)
        end=offset+item['samples']
        group,words=boundaries(list(block),item,audit,edits[k],offset)
        shot=dict(id=k,shot=name,start48=offset,end48=end,start=frame(offset),count=frame(end)-frame(offset),
                  cues=[c['id'] for c in group],file=item['file'],sha256=item['sha256'])
        if n==115 and name=='G2':
            # The last three pictures' worth of samples are digital silence after 할까요.
            # Begin the next demo during that rest. All 48 kHz samples remain in the file.
            count=shot['count']-247
            edge=shot['start']+247
            require(0<count<=3 and group[-1]['captionEnd']<=edge and not any(raw[2*(edge*800-offset):]),
                    'Check game to demo transition')
            group[-1]['count']-=count
            shot['pictureEnd']=edge
        if n==115 and name=='D7':
            edge=shots[-1]['pictureEnd']
            group[0]['count']+=group[0]['start']-edge
            group[0]['start']=edge
            shot['pictureStart']=edge
        for c in group:
            i=c['id']
            game=name in p['gameShots']
            if game:
                record=p['gameShots'][name]
                cut,=record['cuts']
                anchor=next(a for a in record['anchors'] if a['id']==i)
                phrase=anchor['spokenKo']
            else:
                phrase,tick=labels.ANCHORS[i]
            change=marker(c,words,phrase,offset)
            c.update(anchorFrame=change['frame'],changes=change)
            if game:
                start=START[n][name]+c['start']-shot['start']
                stop=start+c['count']
                pos=start+c['anchorFrame']-c['start']
                a,b=anchor['sourceF60']
                lo,hi=cut['sourceF60']
                require(lo<=start<stop<=hi and a<=pos<b,f'Source range {n}/{i}: {start},{stop},{pos}')
                c.update(sourcePts=list(range(start*256,stop*256,256)),sourceSha=record['sha256'],
                         viewport=cut['viewport'],sourceFrame=pos,sourceAudio=False)
                require(c['sourcePts']==cut['pts'][start-lo:stop-lo],'Game cadence')
            else:
                run=(0,61) if n==115 else labels.RUNS[i]
                c['clockFrames']=sweep(n,c,tick,run)
                if i in VALUES[n]:
                    c['valueChange']=marker(c,words,VALUES[n][i],offset)
                    c['valueFrame']=c['valueChange']['frame']
        shots.append(shot)
        cues.extend(group)
        offset=end
    require(cues[0]['start']==0 and all(b['start']==a['start']+a['count'] for a,b in zip(cues,cues[1:]))
            and sum(c['count'] for c in cues)==frame(offset),'Clock discontinuity')
    audio=b''.join(pcm)
    game=sum(c['count'] for c in cues if 'sourcePts' in c)
    job=dict(n=n,plan=gate['plan'],voice=gate['voice'],audit=gate['audit'],gate=gate,
             rate=48000,samples48=offset,pcmSha=digest(audio),fps=60,frames=frame(offset),
             gameFrames=game,engineFrames=frame(offset)-game,shots=shots,cues=cues,paddingSamples=0,
             sourceAudio=False,localReviewOnly=True,humanApproved=False,videoComplete=False)
    import_module(f'compose{n}')._validate(job)
    return job,(voice,report,edits),audio
