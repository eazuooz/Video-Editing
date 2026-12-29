"""Align bilingual cue breaks to the approved readings, retain all source samples."""
from course_scope import *
from pronounce import speech
from voice import read_aloud
import timeline61 as t
import soundfile as sf
import numpy as np
import math, functools
from opening import font
from take_leveling import level

@functools.lru_cache(22000)
def width(s):
    return font(48).getlength(s)
def aligned(k,ko,en):
    # Keep multiword node names and Korean particles with their identifier.
    kt=ko.split();et=en.split()
    def weights(xs,ko):
        return [0]+list(np.cumsum([max(1,len(t._letters(speech(k,x) if ko else x))) for x in xs]))
    a,b=weights(kt,True),weights(et,False)
    def split(words,w,count,language,targets):
        L=len(words);cost={0:(0.,[])}
        for p in range(count):
            out={}
            for j,(value,old) in cost.items():
                for i in ([L] if p==count-1 else range(j+1,L-(count-p-1)+1)):
                    if i<=j:continue
                    s=' '.join(words[j:i]);ln=len(s)
                    if language=='ko':
                        if ln>46 or width(s)>=1550:break
                    elif ln>80 and i>j+1:break
                    length=w[i]-w[j]; goal=(targets[p+1]-targets[p])*w[-1]
                    score=((length-goal)/max(5,goal*.55))**2
                    if length<(5 if language=='ko' else 6):score+=3
                    if language=='ko':
                        if ln>26:score+=((ln-26)/3)**2
                        if i<L:
                            if s[-1] in '?!.' :score-=4
                            elif s[-1] in ',:':score-=1.5
                            elif s.endswith(('면','고','는','서','게','다음','때','뒤','지만','죠','고요')):score-=.7
                            if words[i] in ['수','때','걸','쪽','것','게','뒤','중','후','전','그리고요.','위','한테','거예요.']:score+=6
                            if re.search(r'[A-Za-z0-9]$',s) and re.match(r'[A-Za-z]',words[i]):score+=4
                    else:
                        if ln>54:score+=((ln-54)/10)**2
                        if i<L:
                            if words[i-1].lower() in 'to the or as and for it an a of in is if on by with then your this each just its from at that'.split():score+=3
                            if s[-1] in '?!.' :score-=2.5
                            elif s[-1] in ',;:':score-=.8
                            score+=((w[i]/w[-1]-targets[p+1])*count*2.3)**2
                    if i not in out or out[i][0]>value+score:out[i]=(value+score,old+[s])
            cost=out
        return cost.get(L)
    best=None
    for count in range(1,min(10,len(et),len(kt))+1):
        if count*44<len(ko) or count*80<len(en) or count>max(2,a[-1]//7):continue
        ko_split=split(kt,a,count,'ko',[i/count for i in range(count+1)])
        if not ko_split:continue
        clock=[0]+list(np.cumsum([max(1,len(t._letters(speech(k,x)))) for x in ko_split[1]]))
        en_split=split(et,b,count,'en',[x/clock[-1] for x in clock])
        if not en_split:continue
        value=ko_split[0]+.45*en_split[0]+((count-a[-1]/15)*1.55)**2
        if not best or value<best[0]:best=(value,list(zip(ko_split[1],en_split[1])))
    assert best,(k,ko,en)
    return best[1]

def cues(key):
    script=lesson(key)
    cache=WORK/(key+'-cues.json')
    recipe=sha(HERE/'episodes'/(key+'.json'))+sha(HERE/'course_sound.py')+sha(HERE/'pronounce.py')
    if cache.exists() and read(cache)['recipe']==recipe:return read(cache)['lines']
    lines=[]
    for s in script['scenes']:
        pairs=aligned(key,s['ko'],s['en'])
        for j,lg in enumerate(('ko','en')):
            assert ' '.join(q[j] for q in pairs)==' '.join(s[lg].split())
        assert max(width(p[0]) for p in pairs)<1550
        lines.append(pairs)
    save(cache,dict(recipe=recipe,lines=lines));return lines

def clean_pause(key,n,digest,x,sr):
    # A quiet stray plosive at 6.22 s before 빨간 in this specific take.
    # Leave the actual word (6.35 s), alignment and source WAV intact.
    if (key,n,digest)==('7.4',3,'32cccfa49d90706093076f802888177d4f34be909e722cc09b561df816705e9f'):
        assert sr==24000 and len(x)==278400
        a,b,fade=148800,151680,240
    elif (key,n,digest)==('7.3',10,'65e90f37d5b329479d1079951c0a481b945e26d32016b525957864235a3db8d4'):
        # Two short ticks in the gap after 'in', before 'Game' at 2.40 s.
        assert sr==48000
        a,b,fade=round(2.07*sr),round(2.32*sr),round(.015*sr)
        assert np.max(np.abs(x[a:b]))<.07
    else:
        return []
    envelope=np.full(b-a,.01,dtype=x.dtype)
    envelope[:fade]=np.linspace(1,.01,fade)
    envelope[-fade:]=envelope[:fade][::-1]
    x[a:b]*=envelope
    return [dict(startSample=a,endSampleExclusive=b,fadeSamples=fade,attenuationDb=40)]

def build(key,job,items=None,lines=None):
    if lines is None:lines=cues(key)
    if items is None:
        assert ready_audio(key)
        items=plan(key)
    t.use(take_rate(key))
    reports=[];rows=[];chunks=[];start=0
    held=lesson(key)['scenes'];assert len(held)==len(items)
    for n,(spoken,path) in enumerate(items,1):
        pairs=lines[n-1]
        assert t._letters(spoken)==t._letters(read_aloud(key,' '.join(q[0] for q in pairs)))
        x,sr=sf.read(path,dtype='float32')
        assert x.ndim==1 and sr==t.RATE and len(x)>=t.RATE and np.isfinite(x).all()
        spokenCues=[(read_aloud(key,s),en) for s,en in pairs]
        # Cue positions come from the take as recorded. Phrase levelling
        # changes gain only, so every sample keeps its place.
        starts,_=t._align(x,spokenCues)
        sourceMedian=t._median(x,sr)
        x,evened=level(x,sr,[starts[i]/60 for i in range(1,len(pairs)) if pairs[i-1][0].rstrip()[-1:] in '.?!'])
        median=t._median(x,sr)
        assert -56<median<0,(key,n,'silence',median)
        gain=float(np.clip(-22-median,-12,12))
        lead=6 if n==1 else 0
        gap=32 if n==len(items) else 16
        # An optional pause after a scene, so that the viewer can do what was just asked. Seconds, 0 when not given.
        gap+=round(60*float(held[n-1].get('hold',0)))
        frames=lead+math.ceil(len(x)/t.SPF)+gap
        cuesHere=[[j+lead if j else 0,*line] for j,line in zip(starts,pairs)]
        # Avoid a fast flash at a clause boundary.
        for i in range(1,len(cuesHere)):
            c=cuesHere[i];c[0]=max(cuesHere[i-1][0]+57,min(c[0],frames-57*(len(cuesHere)-i)))
        assert frames-cuesHere[-1][0]>=45
        rows.append(dict(scene=n,start=start,frames=frames,cues=cuesHere))
        ms=t.RATE//100;tail=t._measure(x[-3*ms:],ms,ms)
        digest=sha(path)
        cleanup=clean_pause(key,n,digest,x,sr)
        x*=10**(gain/20);x[:48]*=np.linspace(0,1,48);x[-48:]*=np.linspace(1,0,48)
        begin=(start+lead)*t.SPF
        reports.append(dict(scene=n,file=path.name,sha256=digest,startSample24k=begin,endSample24kExclusive=begin+len(x),
          sourceSamples=len(x),activeMedianDb=round(median,2),sourceActiveMedianDb=round(sourceMedian,2),phraseLevelling=evened,
          gainDb=round(gain,2),lastThree10msDb=[round(float(v),2) for v in tail],
          effectiveSyllablesPerSecond=round(len(t._letters(spoken))*sr/len(x),2)))
        if cleanup:reports[-1]['pauseCleanup']=cleanup
        start+=frames;chunks.append(np.pad(x,(lead*t.SPF,start*t.SPF-begin-len(x))))
    job.mkdir(parents=True,exist_ok=True)
    mono=job/'narration24.wav';mix=job/'mix.wav'
    sf.write(mono,np.concatenate(chunks),t.RATE,subtype='FLOAT')
    result=t._master(mono,mix,start*t.SPF*(t.MASTER//t.RATE))
    log=WORK/(key+'-voice.log');flagged={}
    if log.is_file():
        for ln in log.read_text(encoding='utf-8',errors='replace').splitlines():
            if ln.startswith('Rendered ') and 'best of' in ln:flagged[ln.split()[1]]=ln[:100]
    flags=t._review(mix,reports,flagged)
    save(job/'timeline.json',rows);save(job/'audio-qa.json',dict(sceneLevels=reports,reviewRanges=flags,measurements=result))
    for field,lang in enumerate(['ko','en'],1):save(job/(key+'.'+lang+'.srt'),t._srt(rows,field))
    return rows

if __name__=='__main__':
    rootcheck()
    for key in NEW:
        a=cues(key);print(key,len(a),sum(map(len,a)),max(len(c[0]) for b in a for c in b),flush=True)
