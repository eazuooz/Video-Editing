from build3 import *
notes={}
for ln in (Z/'beats.txt').read_text('utf8').splitlines():
 if ln.startswith('#'):
  k,intro,eng,diff=ln[1:].split('|')
  notes[k]=dict(intro=intro,eng=eng,diff=diff,maps=[])
 elif ln.strip():
  n,st,why=ln.split(' ',2);notes[k]['maps'].append([int(n),st,why])
def features(k):
 full=read(Z/f'timeline-{k}.json')
 prior=read(X/'notes.json')[k]
 topic=notes[k]
 maps=[]
 for t,idx,why in topic['maps']:
  c=next(c for c in full['cues'] if c['stage']==idx[0] and c['ordinal']==int(idx[1:]))
  maps.append(dict(ref=t,sec=round(c['start']/60,2),why=why))
 return dict(before=prior['before'],after=' → '.join(dict.fromkeys(c['tag'] for c in full['cues'] if c['ordinal']==0)),same=topic['intro'],diff=topic['diff']),maps
