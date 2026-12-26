"""Sentences of each video with their time slot and a length budget per language."""
import json,re
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/next6'); B=json.load(open(O/'beds.json'))
RATE={'en':13.5,'de':13.5,'es':13.5,'fr':13.4,'it':13.0,'pt':13.0,'ru':12.5,'ja':6.2,'zhs':4.4}
sec=lambda t:sum(float(x)*k for x,k in zip(t.replace(',','.').split(':'),(3600,60,1)))
for e,m in B.items():
    cues=[]
    for b in re.split(r'\n\s*\n',Path(m['srt']).read_text(encoding='utf8').replace('\r','').strip()):
        L=b.split('\n'); a,z=[sec(x.strip()) for x in L[1].split('-->')]; cues.append((a,z,' '.join(L[2:]).strip()))
    U=[]
    for a,z,t in cues:
        if U and not re.search(r'[.?!…]["”’]?$',U[-1]['ko']): U[-1]['ko']+=' '+t; U[-1]['end']=z
        else: U.append(dict(start=a,end=z,ko=t))
    dur=m['seconds']
    for i,u in enumerate(U):
        nx=U[i+1]['start'] if i+1<len(U) else min(dur-.1,u['end']+1.0); u['slot']=round(nx-u['start'],2); u['max']={l:int(r*1.1*(u['slot']-.12)) for l,r in RATE.items()}
    json.dump(dict(id=m['video'],episode=e,duration=dur,units=U),open(O/f'src/{e}.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    print(e,len(U),'lines; longest slot',max(u['slot'] for u in U))
with open(O/'lines.txt','w',encoding='utf8') as f:
    for e in B:
        s=json.load(open(O/f'src/{e}.json',encoding='utf8')); f.write(f'\n## {e}\n')
        for i,u in enumerate(s['units']): f.write(f'{i} | {u["slot"]}s | '+' '.join(f'{l}≤{v}' for l,v in u['max'].items())+f' | {u["ko"]}\n')
