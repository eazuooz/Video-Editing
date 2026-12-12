from pathlib import Path
import sys
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent/'gameplay'))
from newvoice import *
import common
D=V.parent/'v3'
A,W,O,Q=[D/x for x in ['audio','work','output','review']]
for p in (A,W,O,Q):p.mkdir(exist_ok=True,parents=True)
base.B=D;base.W=W
book={};fresh=[]
for line in (Z/'script.txt').read_text('utf8').splitlines():
 if line.startswith('#'):
  k,t,b,en=line[1:].split('|')
  book[k]=dict(top=t,bot=b,english=en,game=extra[k]['game'],cues=[])
  v1=read(H/f'timeline-{k}.json')['cues']
 elif line:
  s,tag,*a=line.split('|')
  if len(a)==1:
   for key in a[0].split():
    game=key.startswith('g')
    item=(extra[k]['cues'] if game else v1)[int(key.lstrip('g'))]
    book[k]['cues'].append(dict(ko=item['ko'],en=item['en'],key=item['key'],origin=2 if game else 1,stage=s,tag=tag))
  else:
   ko,en=a
   item=dict(ko=ko,en=en,key=f"{k}-n{len(fresh):03}",origin=3,stage=s,tag=tag)
   book[k]['cues'].append(item);fresh.append(item)
assert list(book)==list(extra)

@contextlib.contextmanager
def reserve(phase):
 # A new external editor can appear during the second live scan.
 # Retry only before yielding control to the application.
 for attempt in range(180):
  started=False
  try:
   with base.reserve(phase):
    started=True
    yield
   return
  except RuntimeError as e:
   if started or 'Another Unity editor or batch worker is running' not in str(e):raise
   print('Rechecking ownership after external Unity launch',flush=True)
   time.sleep(8)
 raise TimeoutError('No stable interval to enter '+phase)
