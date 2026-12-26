"""One job over all Shorts, one after another on a single timeline, so the voice model is loaded once. usage: make_job.py en,de,ru"""
import json,sys
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/elden35'); L=sys.argv[1].split(','); T={l:json.load(open(O/f'text/{l}.json',encoding='utf8')) for l in L}; t=0.0; U={l:[] for l in L}; E=[]
for f in sorted((O/'src').glob('*.json')):
    s=json.load(open(f,encoding='utf8')); e=s['episode']; E.append(dict(episode=e,id=s['id'],offset=round(t,3),duration=s['duration'],first=len(U[L[0]]),count=len(s['units'])))
    for i,u in enumerate(s['units']):
        for l in L: U[l].append(dict(start=round(t+u['start'],3),end=round(t+u['end'],3),limit=round(t+min(u['start']+u['slot'],s['duration']-.1),3),text=T[l][e][i]))
    t+=s['duration']
json.dump(dict(id='elden35',duration=round(t,3),episodes=E,units=U),open(O/'jobs/all.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print({l:len(v) for l,v in U.items()},round(t/60,1),'min')
