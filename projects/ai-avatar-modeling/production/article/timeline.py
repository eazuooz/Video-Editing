"""Conform the Korean takes, phrase breaks and translations to a 60 Hz timeline."""
from narrate import *
import math,numpy as np,soundfile as sf
sys.path[0:0]=[str(here.parent),str(root/'projects/honey-greenhouse/production')]
import edit as e
import proof
import subtitles
E=w/'edit'
E.mkdir(parents=True,exist_ok=True)
e.E=proof.E=E
spec={k:(ko.split('/'),en.split('/')) for k,ko,en in lines()}
sections=[
 ('000a','라비를 3D로 만들기'),('008a','Tripo에서 Astra, Opus까지'),
 ('031a','얼굴의 기본 형태 고르기'),('068a','그림과 모델 포개기'),('068g','게임 모델의 눈 구조'),
 ('096a','깜박일 때의 눈꺼풀'),('068l','부위별 윤곽 오차 재기'),('137a','카메라 거리와 각도'),
 ('150a','한 곳씩 수정하기'),('174a','머리카락의 두께 살리기'),('188a','셰이더와 조명 바꾸기'),('227a','완성된 라비')]
def chapter(k):
    keys=list(spec)
    return max(i for i,(start,_) in enumerate(sections) if keys.index(start)<=keys.index(k))
def cut_source(k):
    if k=='206e':return 2
    if k=='068l':return 110
    if k=='137d':return 143
    return int(k[:3])
def timing(required=False):
    rows=[];t=0
    for i,(k,(ko,en)) in enumerate(spec.items(),1):
        f=take(k);lead=14 if i==1 else 0
        if required:assert f.is_file(),k
        if f.is_file():
            info=sf.info(f)
            assert info.samplerate==48000 and info.channels==1 and 1.35<=info.duration<=18,(k,info.duration)
            n=math.ceil(info.frames/800)
        else:n=round(60*max(3,len(speak(' '.join(ko)))/8.15))
        gap=16
        if i<len(spec) and list(spec)[i] in dict(sections):gap=35
        if i==len(spec):gap=105
        count=n+lead+gap
        rows.append(dict(i=i,key=k,ko=' '.join(ko),en=' '.join(en),first=t,start=(t+lead)/60,end=(t+lead+n)/60,count=count,section=chapter(k),block=cut_source(k)))
        t+=count
    return rows
def groupkey(k):
    if k.startswith(('002','062','110','143')):return k[:3]
    if k=='068l':return '110'
    if k=='137d':return '143'
    return k
def grouped(rows):
    from itertools import groupby
    return [(k,list(q)) for k,q in groupby(rows,key=lambda i:groupkey(i['key']))]
def sentences(rows,cp):
    subtitles.voicefile=take
    subtitles.spoken=speak
    out=[]
    for r in rows:
        k=r['key']
        ko,en=spec[k]
        times=subtitles.splits(k,ko,r['start'],r['end'])
        for i,(a,b) in enumerate(zip(ko,en)):
            emph={}
            for term,translation,role in accents.get(k,[]):
                if term not in a:continue
                for lang,txt,word in [('ko',a,term),('en',b,translation)]:
                    pos=txt.index(word)
                    emph[lang]=cp.emphasis_span(dict(start=pos,end=pos+len(word),role=role),txt)
            cue=dict(start=times[i],end=times[i+1],ko=a,en=b,source=k,line=r['i'],emphasis=emph)
            assert cue['end']>cue['start']+.34,(k,cue)
            out.append(cue)
    return out
accents={k:[(a,b,role)]for k,a,b,role in [
 ('000a','라비','Rabi','term'),('008b','Tripo','Tripo','term'),('008c','Astra','Astra','term'),
 ('008d','Opus 5.6','Opus 5.6','term'),('031b','Fable 5.2','Fable 5.2','term'),
 ('037c','메시','mesh','term'),('055a','Charakuru','Charakuru','term'),('055b','VRM','VRM','term'),
 ('062b','턴테이블','turntable','term'),('068c','하늘색','Cyan','term'),
 ('068g','11개','11','result'),('068j','188개에서 426개','188 and 426','result'),
 ('096b','경계','seam','problem'),('100c','리토폴로지','retopology','term'),
 ('114a','192개','192','result'),('124c','0.14픽셀','0.14 pixels','result'),
 ('131b','히트맵','heatmap','term'),('137a','정투영','orthographic projection','term'),
 ('137b','원근 투영','perspective projection','term'),('150c','20시간','20 hours','result'),
 ('170b','82%','82%','term'),('174g','웨이트','weight','term'),
 ('188d','MToon','MToon','term'),('200a','법선','normals','term'),
 ('206c','80%','80%','term'),('219d','1.9배','1.9 times','term')]}
def captions(rows,target=None):
    subtitles.phrases=sentences
    cues=subtitles.emit(rows,target,e.cp,e.cp.wrap)
    assert len(cues)==sum(len(spec[row['key']][0]) for row in rows)
    for q in cues:
        assert len(q['lines_ko'])==1,q
    return cues
def audio_timeline(rows,folder=E):
    total=sum(r['count'] for r in rows)
    with sf.SoundFile(folder/'narration.wav','w',samplerate=48000,channels=1,subtype='PCM_24') as f:
        for r in rows:
            take_pcm,hz=sf.read(take(r['key']),dtype='float32')
            first=round(r['start']*48000)
            assert f.tell()<=first and hz==48000 and r['end']*48000-first-len(take_pcm)<801
            f.write(np.zeros(first-f.tell(),np.float32));f.write(take_pcm)
        f.write(np.zeros(total*800-f.tell(),np.float32))
    cues=captions(rows,folder)
    for r in rows:
        for lang in ('ko','en'):
            assert ' '.join(q[lang]for q in cues if q['line']==r['i'])==r[lang]
    save(folder/'captions.json',cues)
    save(folder/'timing.json',dict(rows=rows,frames=total))
    if folder==E:
        assert len(rows)==len(spec)
        save(w/'lines.json',[dict(id=r['i'],text=speak(r['ko']))for r in rows])
        save(here/'script.json',dict(source='part-01.txt through part-05.txt',fps=60,scenes=rows,cues=cues))
    return total
if __name__=='__main__':
    t=timing()
    q=captions(t)
    print(len(t),'lines,',len(q),'paired cues,',sum(y['count'] for y in t)/60,'sec')
