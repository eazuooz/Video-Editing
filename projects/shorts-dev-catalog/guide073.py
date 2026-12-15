"""Inspect the recorded 073 views with the same labels as the film."""
import re, sys
import pilot073 as native
import grid073 as grid
from decisions import *
from PIL import Image,ImageDraw


def review(stem):
 assert re.fullmatch('pennant073-[a-f0-9]{16}',stem)
 f=native.root/(stem+'-record.json')
 report=read(f)
 folder=W/stem
 kind=report['config']['kind']
 assert kind in ('probe','pilot')
 rows=native.pilot_rows() if kind=='pilot' else native.probe_rows()
 cfg=native.inputs(kind,rows,native.file+'.txt')[0]
 if stem=='pennant073-f0e80eee3d703ba0':
  assert kind=='probe' and sha(folder/'trace.csv')=='fc722d94b331679ae24955d2bed6f84f59ea07555df4908f46ee3083173656fc'
  cfg['driver']='48e9899bf76cde67eef543f0e27588493199c23bab2ee92f45935108117b8b57'
 assert cfg==report['config']
 assert native.validate(folder,report['config'],rows)==report
 driver=sha(P/'grid073.py')
 target=native.root/f'pennant-guide-{sha(f)[:8]}{driver[:8]}{sha(Path(__file__))[:8]}'
 target.mkdir(exist_ok=True)
 state=target/'frames.json'
 if state.exists():
  result=read(state)
  assert result['inputs']==sha(f) and result['driver']==driver
  assert all(sha(target/k)==h for k,h in result['sheetHashes'].items())
  print(state,sha(state))
  return
 pages={}
 for first in range(0,len(rows),36):
  subset=rows[first:first+36]
  sheet=Image.new('RGB',(6*204,226*((len(subset)+5)//6)),'#10243a')
  pen=ImageDraw.Draw(sheet)
  for j,s in enumerate(subset):
   x,y=j%6*204,j//6*226
   im=grid.panel(folder,first+j,s)
   assert im.size==(902,902)
   sheet.paste(im.resize((202,202),Image.Resampling.LANCZOS),(x,y))
   pen.text((x+5,y+204),f"{first+j}   #{s['id']} +{s['tick']}")
  page=target/f'{first//36:02}.jpg'
  sheet.save(page,quality=97)
  pages[page.name]=sha(page)
 store(state,dict(inputs=sha(f),driver=driver,reviewer=sha(Path(__file__)),selected=len(rows),sample=list(range(len(rows))),sheetHashes=pages))
 print(state,sha(state))

if __name__=='__main__':
 with reserve('check-pennant073'):review(sys.argv[1])
