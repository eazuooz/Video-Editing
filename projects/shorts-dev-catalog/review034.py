"""Compare Unity views to decision markers and the spoken changes. Private diagnostic sheets only."""
from cue034 import *
from grid034 import grid,Image,ImageDraw
def inspect():
 gate=read(P/'trials/034-voice-gate.json')
 path=Q/'034'/gate['timingPath'];t=read(path)
 assert sha(path)==gate['timing']
 assert sha(P/'drafts/CatalogSound034-before-contact.cs.txt')==t['nativeSource']
 assert sha(P/'cue034.py')==t['implementation'] and sha(W/t['score'])==t['scoreSha']
 base=Q/'034'
 candidates=[f for f in base.glob('capture-sound034-*.json') if read(f)['inputs']['timing']==sha(path)]
 report,=candidates
 engine=read(report)
 header=dict(capture=sha(report),timing=sha(path),grid=sha(P/'grid034.py'),driver=sha(Path(__file__)))
 key=native.digest(json.dumps(header,sort_keys=True).encode())[:16]
 out=base/('review034-'+key+'.json')
 if out.exists():
  data=read(out)
  assert data['header']==header and all(sha(base/k)==h for k,h in data['sheets'].items())
  print(out,sha(out));return
 with reserve('grid-034'):
  pages={};selected=[]
  for c in t['cues']:
   if 'views' not in c:continue
   i=c['id']
   a=len(c.get('sourcePts',[]))
   tests={a,c['count']-1}
   if i!=33:tests.update([c['speechFrames']//2,c['speechFrames']-1])
   for n in c['edges'].values():tests.update([max(n-1,a),n])
   for item in slots.get(i,{}).get('items',[]):
    m,n=item['firstFrame'],item['stopFrame']
    tests.update(c['speechFrames']+j for j in (m-1,m,(m+n)//2,n-1))
   for v in sorted(tests):
    im=grid(c,v,engine)
    assert im.size==(902,902)
    selected.append((i,v))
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
