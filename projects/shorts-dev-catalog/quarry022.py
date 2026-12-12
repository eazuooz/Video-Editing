"""A counted, replayable bridge-site experiment. The numbers describe this demo only."""
from decisions import *
from fractions import Fraction
def run(load,finish,method,progress=True):
 assert method in ('carry','cart','line')
 items=[];stock=[];work=[]
 for tick in range(finish//load):
  # The belt carries a single stone in each slot. Only carrying and pushing require return trips.
  start=2*tick
  for offset in range(load):
   n=len(items)
   items.append(dict(id=n,trip=tick,source=n%5,row=n//5,pick=start,drop=start+1,bridge=n//2 if progress else None,slot=n%2))
   stock.append(n+1)
  if method!='line':work.append((start,start+2))
 assert len(items)==len(set(i['id']for i in items))==finish
 assert stock==list(range(1,finish+1))
 return dict(items=items,walks=len(work),segments=[x['drop']for x in items if progress and x['slot']==1],method=method)
def test():
 manual=run(1,10,'carry')
 cart=run(2,10,'cart')
 line=run(1,10,'line')
 bulk=run(1,10,'carry',False)
 assert [v['walks']for v in (manual,cart,line)]==[10,5,0]
 assert all(len(r['segments'])==5 for r in (manual,cart,line))
 assert bulk['segments']==[] and [i['drop']for i in manual['items']]==[i['drop']for i in bulk['items']]
 paths=dict(locked=['start','quarry','bridge','dock'],choices=[['start','quarry','bridge','dock'],['start','stepping-stones','dock']])
 assert all(p[-1]==paths['locked'][-1] for p in paths['choices']) and 'quarry'not in paths['choices'][1]
 return dict(control=bulk,manual=manual,cart=cart,line=line,paths=paths,unit='one delivery and return per two model ticks',assumptions='10 stones per bridge, fixed distance, equal trip time, machine preinstalled and powered. The empty late-progress case hides the count until the end. No player psychology or game balance is measured.')
if __name__=='__main__':
 data=test()
 out=W/('quarry022-'+sha(Path(__file__))[:16]+'.json')
 if out.exists():assert read(out)==data
 else:store(out,data)
 print(out,sha(out))
