"""Match editorial phrase breaks to the actual 48 kHz Korean performance."""
from record import *
import re
import numpy as np
import soundfile as sf

def weight(text):
    text=spoken(text.replace('Charakuru','캐러쿠루').replace('GitHub','깃허브').replace('Tripo','트리포').replace('Codex','코덱스').replace('35°','삼십오 도'))
    return len(re.sub('[^가-힣]','',text))+.35*text.count(' ')+1.2*(text[-1] in ',.?!')
def splits(key,ko,initial,end):
    if len(ko)==1:return [initial,end]
    f=voicefile(key)
    if f.exists():
        raw,hz=sf.read(str(f))
        samples=raw[:len(raw)//480*480].reshape(-1,480)
        rms=np.sqrt((samples**2).mean(axis=1))
        envelope=np.convolve(rms,np.ones(9)/9,'same')
        ref=np.percentile(rms,85)
    fractions=np.cumsum([weight(a) for a in ko])
    marks=[initial]
    for j,x in enumerate(fractions[:-1]):
        t=(end-initial)*x/fractions[-1]
        snapped=t
        if f.exists():
            times=np.arange(len(envelope))*.01
            allowed=(times>=t-.545)&(times<=t+.545)&(times>(marks[-1]-initial)+.79)&(times<end-initial-.83)
            cost=np.clip(envelope/ref,0,1)+.113*((times-t)/.545)**2
            if np.any(allowed):
                sel=np.argmin(np.where(allowed,cost,99))
                sn=times[sel]
                a=b=sel
                if envelope[sel]<ref*.075:
                    while a>1 and envelope[a-1]<ref*.075:a-=1
                    while b<len(rms)-2 and envelope[b+1]<ref*.075:b+=1
                    sn=(a+b)/200
                snapped=sn
        marks.append(initial+round(snapped*60)/60)
    marks.append(end)
    return marks
def phrases(rows,cp):
    specs=[line.split('|') for line in (src/'cues.txt').read_text(encoding='utf8').splitlines() if line.strip()]
    assert len(specs)==len(rows)
    out=[]
    for r,(key,breaks,english,*accent) in zip(rows,specs):
        assert r['key']==key
        parts=[];words=r['ko'].split()
        for last in breaks.split():
            index=next((n+1 for n,w in enumerate(words) if w.endswith(last)),None)
            if index is None:raise ValueError((key,last,words))
            parts.append(' '.join(words[:index]));words=words[index:]
        parts.append(' '.join(words))
        translated=english.split(' / ')
        assert len(parts)==len(translated) and ' '.join(parts)==r['ko'],(key,parts,translated)
        t=splits(key,parts,r['start'],r['end'])
        r['en']=' '.join(translated)
        matched=False
        for j,(ko,en) in enumerate(zip(parts,translated)):
            cue=dict(start=t[j],end=t[j+1],ko=ko,en=en,source=key,line=r['i'],emphasis={})
            assert cue['end']>cue['start'],cue
            if accent:
                a,b,role=accent[0].split('/')
                if a in ko and not matched:
                    for lang,term in [('ko',a),('en',b)]:
                        i=cue[lang].find(term)
                        assert i>=0,(cue,term)
                        cue['emphasis'][lang]=cp.emphasis_span(dict(start=i,end=i+len(term),role=role),cue[lang])
                    matched=True
            out.append(cue)
        assert not accent or matched,(key,accent)
    return out

def emit(rows,folder,cp,wrap):
    regular=cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
    heavy=cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
    cues=phrases(rows,cp)
    for lang in ['ko','en']:
        srt='';ass=cp.ass_header('Malgun Gothic')
        for n,q in enumerate(cues,1):
            q['number']=n
            lines=wrap(q[lang],regular)
            assert lines and ' '.join(lines)==q[lang],(n,lang,q)
            text='\n'.join(lines)
            geometry=cp.geometry(text,regular,heavy,q['emphasis'].get(lang))
            q['lines_'+lang]=lines
            srt+=f"{n}\n{cp.srt_stamp(q['start'])} --> {cp.srt_stamp(q['end'])}\n{text}\n\n"
            ass+=cp.ass_events(q,geometry,lang)
        if folder:
            (folder/f'captions.{lang}.srt').write_text(srt,encoding='utf8')
            (folder/f'captions.{lang}.ass').write_text(ass,encoding='utf8')
    return cues
