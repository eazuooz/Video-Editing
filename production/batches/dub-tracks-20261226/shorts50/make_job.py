"""One job per language over all Shorts that need it, on one shared timeline. usage: make_job.py es,pt,..."""
import json,sys
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/shorts50'); S=[json.load(open(f,encoding='utf8')) for f in sorted((O/'src').glob('*.json'))]
for l in sys.argv[1].split(','):
    T=json.load(open(O/f'text/{l}.json',encoding='utf8')); t=0.0; U=[]; E=[]
    for s in S:
        e=s['episode']
        if l in s['langs']:
            assert len(T[e])==len(s['units']),e; E.append(dict(episode=e,id=s['id'],offset=round(t,3),duration=s['duration'],first=len(U),count=len(s['units'])))
            for i,u in enumerate(s['units']): U.append(dict(start=round(t+u['start'],3),end=round(t+u['end'],3),limit=round(t+min(u['start']+u['slot'],s['duration']-.1),3),text=T[e][i]))
        t+=s['duration']
    json.dump(dict(id='shorts50',duration=round(t,3),episodes=E,units={l:U}),open(O/f'jobs/{l}.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(l,len(E),'Shorts',len(U),'lines',sum(len(u['text']) for u in U),'letters')
