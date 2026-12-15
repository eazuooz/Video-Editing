"""Inspect the recorded 062 views with the same labels as the film."""
import re, sys
import pilot062 as native
import grid062 as grid
from decisions import *
from PIL import Image,ImageDraw


def review(stem):
 assert re.fullmatch('route062-[a-f0-9]{16}',stem)
 f=native.root/(stem+'.json')
 report=read(f)
 folder=W/stem
 rows=native.pilot_rows()
 assert report['inputs']==native.inputs('pilot',rows,native.file+'.txt')[0]
 assert native.inspect_capture(folder,report['inputs'],rows)==report['frames']
 driver=sha(P/'grid062.py')
 target=native.root/f'route-guide-{sha(f)[:8]}{driver[:8]}{sha(Path(__file__))[:8]}'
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
 with reserve('check-route062'):review(sys.argv[1])
