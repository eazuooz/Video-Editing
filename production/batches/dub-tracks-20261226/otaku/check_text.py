"""check_text.py <lang> : one spoken line per unit. Prints lines over the length budget, digits and leftovers; writes text/<lang>.json when clean."""
import json,re,sys
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/otaku'); S=json.load(open(O/'src/otaku.json',encoding='utf8'))['units']
for l in sys.argv[1:]:
    x=[a.strip() for a in open(O/f'text/{l}.txt',encoding='utf8').read().split('\n') if a.strip()]; bad=0
    if len(x)!=len(S): print(l,'has',len(x),'lines, needs',len(S)); bad=1
    for i,(u,a) in enumerate(zip(S,x)):
        n=re.sub(r'[\W_]+','',a); g=len(re.findall('[A-Za-z]',n)) if l in('zhs','ja') else 0; k=round(len(n)-.6*g); w=[]   # Latin names in Chinese or Japanese take about 0.4 of a character per letter
        if k>u['max'][l]: w.append(f'{k}/{u["max"][l]}')
        if re.search(r'\d',a) and l not in('ja','zhs','en'): w.append('digit')
        if re.search('[가-힣]',a): w.append('Korean')
        if w: bad+=1; print(l,i,'; '.join(w),'|',a)
    used=sum(len(re.sub(r'[\W_]+','',a)) for a in x); print(l,len(x),'lines,',bad,'to fix, letters',used,'of',sum(u['max'][l] for u in S))
    if not bad: json.dump(x,open(O/f'text/{l}.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
