"""Sentences of each uploaded Short with their time slot and a length budget per language."""
import json,re
from pathlib import Path
import soundfile as sf
O=Path('E:/YamyamProduction/dub-tracks/elden35'); M=json.load(open('C:/Users/1/AppData/Local/Temp/claude/s/215997812734/scratchpad/wr/elden-beds.json'))
RATE={'en':13.5,'de':13.5,'es':13.5,'fr':13.4,'it':13.0,'pt':13.0,'ru':12.5,'ja':6.2,'zhs':4.4}
sec=lambda t:sum(float(x)*k for x,k in zip(t.replace(',','.').split(':'),(3600,60,1)))
tot=0; n=0
for e,m in M.items():
    cand=sorted((Path(d) for d in m['dirs']),key=lambda p:p.stat().st_mtime); d=cand[-1]
    if not (d/'ko.srt').exists(): d=[c for c in cand if (c/'ko.srt').exists()][-1]
    cues=[]
    for b in re.split(r'\n\s*\n',(d/'ko.srt').read_text(encoding='utf8').replace('\r','').strip()):
        L=b.split('\n'); a,z=[sec(x.strip()) for x in L[1].split('-->')]; cues.append((a,z,' '.join(L[2:]).strip()))
    U=[]
    for a,z,t in cues:
        if U and not re.search(r'[.?!…]["”’]?$',U[-1]['ko']): U[-1]['ko']+=' '+t; U[-1]['end']=z
        else: U.append(dict(start=a,end=z,ko=t))
    dur=sf.info(str(d/'mix-unmastered.wav')).duration
    for i,u in enumerate(U):
        nx=U[i+1]['start'] if i+1<len(U) else min(dur-.1,u['end']+1.0); u['slot']=round(nx-u['start'],2); u['max']={l:int(r*1.1*(u['slot']-.12)) for l,r in RATE.items()}
    json.dump(dict(id=m['video'],episode=e,dir=str(d),duration=round(dur,3),units=U),open(O/f'src/{e}.json','w',encoding='utf8'),ensure_ascii=False,indent=1); tot+=dur; n+=len(U)
print(len(M),'shorts',n,'lines',round(tot/60,1),'min',sum(len(u['ko']) for f in (O/'src').glob('*.json') for u in json.load(open(f,encoding='utf8'))['units']),'Korean letters')
