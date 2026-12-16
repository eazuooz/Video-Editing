"""Compare Unity views to decision markers and the spoken changes. Private diagnostic sheets only."""
from cue081 import *
from display081 import grid,trace
from PIL import Image,ImageDraw
def inspect():
 path,t=make()
 base=Q/'081'
 candidates=[f for f in base.glob('capture-clap081-*.json') if read(f)['inputs']['timing']==sha(path)]
 report,=candidates
 engine=read(report)
 header=dict(capture=sha(report),timing=sha(path),grid=sha(P/'display081.py'),plate=sha(P/'grid081.py'),driver=sha(Path(__file__)))
 key=native.digest(json.dumps(header,sort_keys=True).encode())[:16]
 out=base/('review081-'+key+'.json')
 if out.exists():
  data=read(out)
  assert data['header']==header and all(sha(base/k)==h for k,h in data['sheets'].items())
  print(out,sha(out));return
 with reserve('grid-081'):
  pages={};selected=[]
  for c in t['cues']:
   if 'views' not in c:continue
   i=c['id']
   tests={0,c['count']//2,c['count']-1}
   for n in c['edges'].values():tests.update([max(n-1,0),n])
   length=score081.TICKS[i]
   for tick in (length//4,length//2,3*length//4,length):
    picks=[j for j in range(len(c["views"])) if int(trace(engine["folder"])[c['views'][j][2]][0]['tick'])==tick]
    tests.add(picks[0])
   if i in score081.LIVE:
    seq=c["clockFrames"]
    a,b=score081.LIVE[i]
    for f in set(score081.schedule(i))|{a,b}:
     if a<=f<=b:
      k=seq.index(f)
      tests.update((max(0,k-1),k))
   for v in sorted(tests):
    im=grid(c,v,engine)
    assert im.size==(902,902)
   # Review a representative frame from each state that changes what the viewer sees.
   sample=set(tests)
   if len(set(row[-1] for row in c["views"]))>1:
    sample.update((c['count']//4,3*c['count']//4))
   for v in sorted(sample):selected.append((i,v))
  for start in range(0,len(selected),24):
   group=selected[start:start+24]
   sheet=Image.new('RGB',(4*268,287*((len(group)+3)//4)))
   d=ImageDraw.Draw(sheet)
   for j,(i,v) in enumerate(group):
    c=t['cues'][i-1];im=grid(c,v,engine)
    x,y=j%4*268,j//4*287
    sheet.paste(im.resize((268,268),Image.Resampling.LANCZOS),(x,y))
    d.text((x+4,y+268),f"{i:02}   +{v}   frame {c['start']+v}")
   p=out.with_name(out.stem+f'-{start//24}.jpg')
   assert not p.exists()
   sheet.save(p,quality=96);pages[p.name]=sha(p)
  store(out,dict(header=header,sheets=pages,samples=selected,fullPlayback=False,approval=False))
  print(out,sha(out),len(selected))
if __name__=='__main__':inspect()
