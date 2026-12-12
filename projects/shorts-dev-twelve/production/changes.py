from base import *
from PIL import Image
changes=[[(10,.5),(12,.5),(13,.8)],[(6,.28),(6,.52),(6,.83)],[(5,.5),(7,.5),(11,.5)],[(4,.5),(8,.5),(11,.5)],[(4,.95),(5,.52),(8,.8)],[(7,.98),(10,.68),(11,.8)],[(8,.05),(8,.6),(8,.94)],[(7,.41),(8,.7),(10,.8)],[(7,.36),(8,.58),(9,.76)],[(6,.8),(9,.8),(12,.8)],[(8,.5),(9,.5),(10,.6)],[(5,0),(6,.24),(7,.85)]]
proof={}
for g in [0,6]:
 thumb=Image.new('RGB',(930,1860),'#101931')
 for j in range(6):
  k=f'{j+g+1:02d}';ep=read(H/f'timeline-{k}.json')
  proof[k]=[]
  for m,(ix,u) in enumerate(changes[j+g]):
   c=ep['cues'][ix];idx=c['start']+int(u*c['count'])
   f=W/'capture'/f'{int(k)}-{idx:05d}.jpg'
   with Image.open(f) as a:thumb.paste(a.resize((306,306),Image.Resampling.LANCZOS),(310*m,310*j))
   proof[k].append(dict(cue=ix,frame=idx,sec=round(idx/60,3),label=c['tag'],sha256=sha(f)))
 thumb.save(Q/f'movement-{g}.jpg',quality=96,subsampling=0)
 if len(sys.argv)>1:break
if len(proof)==12:save(H/'movement.json',proof)
