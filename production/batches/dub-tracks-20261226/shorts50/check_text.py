"""check_text.py <lang> : missing lines, lines over the length budget, digits, leftovers. Letters are counted without spaces and punctuation."""
import json,re,sys
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/shorts50'); l=sys.argv[1]; T=json.load(open(O/f'text/{l}.json',encoding='utf8')); bad=0; over=0; n=0
for f in sorted((O/'src').glob('*.json')):
    s=json.load(open(f,encoding='utf8')); e=s['episode']; t=T.get(e,[])
    if l not in s['langs']: continue
    if len(t)!=len(s['units']): print(e,'has',len(t),'lines, needs',len(s['units'])); bad+=1; continue
    for i,(u,x) in enumerate(zip(s['units'],t)):
        n+=1; k=len(re.sub(r'[\W_]+','',x)); w=[]
        if k>u['max'][l]: w.append(f'{k} letters, at most {u["max"][l]}'); over+=1
        if re.search(r'\d',x) and l not in('ja','zhs','en'): w.append('digit: write it as a word')
        if re.search('[가-힣]',x) or not x.strip(): w.append('Korean or empty')
        if w: bad+=1; print(e,i,'; '.join(w),'|',x)
print(n,'lines,',over,'too long,',bad,'to fix')
