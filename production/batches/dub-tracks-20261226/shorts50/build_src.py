"""Sentences of each Short with their time slot and a length budget per language. Times: the Korean subtitles of the uploaded video."""
import json,re
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/shorts50'); C=json.load(open(O/'cues/all.json',encoding='utf8'))
RATE={'en':13.5,'de':13.5,'es':13.5,'fr':13.4,'it':13.0,'pt':13.0,'ru':12.5,'ja':6.2,'zhs':4.4}; L7=['es','pt','fr','de','it','ru','zhs']
HAND=json.load(open(O/'cues/hand.json',encoding='utf8'))   # spoken lecture clips: automatic captions cut in the middle of sentences
def sentences(cues):
    U=[]
    for a,d,t in cues:
        t=re.sub(r'\s+',' ',t).strip(); z=a+d
        if U and not re.search(r'[.?!…]["”’]?$',U[-1]['ko']): U[-1]['ko']+=' '+t; U[-1]['end']=z
        else: U.append(dict(start=a,end=z,ko=t))
    return U
def lakitu():   # exact sentence times of the project, 11.2 s later because of the opening added before the upload
    sec=lambda t:sum(float(x)*k for x,k in zip(t.replace(',','.').split(':'),(3600,60,1))); q=[]
    for b in re.split(r'\n\s*\n',Path('D:/Github/VideoEditing/projects/shorts-mario64-lakitu-camera/production/captions-v147.ko.srt').read_text(encoding='utf-8-sig').replace('\r','').strip()):
        L=b.split('\n'); x,z=[1000*sec(t.strip())+11200 for t in L[1].split('-->')]; q.append([x,z-x,' '.join(L[2:]).replace('육십사','64').replace('씨 ','C ').replace('에이, 비,','A, B').replace('바이오하자드 이','바이오하자드 2')])
    return [dict(start=100,end=5000,ko='3차원 공간에서는 움직이는 것만큼 어디를 볼지도 큰 문제였습니다.'),dict(start=5100,end=11100,ko='마리오 64는 보는 방향도 직접 바꾸게 해서, 화면 밖의 길까지 스스로 찾게 한 혁신이었죠.')]+sentences(q)
n=0; mins=0
with open(O/'lines.txt','w',encoding='utf8') as f:
    for k,(i,v) in enumerate(C.items()):
        e=f's{k+1:02d}'; U=[dict(start=a,end=z,ko=t) for a,z,t in HAND[i]] if i in HAND else lakitu() if i=='zlpSTp1yL9k' else sentences(v['cues'])
        langs=L7+(['ja'] if v['rows']['ja']=='–' else [])+(['en'] if v['rows']['en']=='–' else [])
        for u in U: u['start']/=1000; u['end']/=1000
        dur=v['len'] if not v.get('dur') else v['dur']
        for j,u in enumerate(U):
            nx=U[j+1]['start'] if j+1<len(U) else min(dur-.1,u['end']+1.0); u['slot']=round(nx-u['start'],2); u['max']={l:int(r*1.1*(u['slot']-.12)) for l,r in RATE.items() if l in langs}
        json.dump(dict(id=i,episode=e,duration=dur,langs=langs,automatic=v['rows'],slug=v['slug'],units=U),open(O/f'src/{e}.json','w',encoding='utf8'),ensure_ascii=False,indent=1); n+=len(U); mins+=dur/60
        f.write(f'\n## {e} {v["slug"] or "lecture clip"}\n')
        for j,u in enumerate(U): f.write(f'{j} | {u["slot"]}s | '+' '.join(f'{l}≤{x}' for l,x in u['max'].items())+f' | {u["ko"]}\n')
        odd=[(j,u['slot'],u['ko'][:30]) for j,u in enumerate(U) if u['slot']<1.2 or u['slot']>12]
        print(e,i,v['slug'],len(U),'lines',' '.join(l for l in langs if l not in L7),odd or '')
print(n,'lines',round(mins,1),'min')
for l in RATE:   # one list per language: line | most letters | Korean
    with open(O/f'lines/{l}.txt','w',encoding='utf8') as f:
        for p in sorted((O/'src').glob('*.json')):
            s=json.load(open(p,encoding='utf8'))
            if l in s['langs']: f.write(f'\n## {s["episode"]} {s["slug"] or "lecture clip"}\n'+''.join(f'{j}|{u["max"][l]}|{u["ko"]}\n' for j,u in enumerate(s['units'])))
