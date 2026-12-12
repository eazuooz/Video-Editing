from take import *
import csv
sourceCuts=[[(0,15,0,5),(15,29,6,10),(29,38,11,13),(38,47.744,14,14)],[(0,20,0,5),(20,36,6,10),(36,49,11,14),(49,53.610667,15,15)],[(0,15,0,3),(15,25,4,5),(25,37,6,7),(37,51,8,10),(51,67.072,11,15)],[(0,22,0,4),(22,35,5,8),(35,51,9,12),(51,69.738667,13,17)]]
def map_inputs():
 out={}
 for k in episodes:
  file=Path('C:/Users/1/Downloads/유니티 로우폴리 에셋')/f'videoplayback ({int(k)}).mp4'
  cues=read(H/f'timeline-{k}.json')['cues']
  ranges=[dict(referenceSecondsApprox=[lo,hi],outputFrames=[cues[i]['start'],cues[j]['start']+cues[j]['count']],firstPhrase=cues[i]['ko'],lastPhrase=cues[j]['ko']) for lo,hi,i,j in sourceCuts[int(k)-1]]
  out[k]=dict(reference=file.name,sha256=sha(file),reusedPixelsOrSound=False,example=episodes[k]['game'],ranges=ranges)
 save(H/'reference-map.json',out)
def trace():
 with (W/'capture/trace.csv').open() as f:rows=[r for r in csv.reader(f) if int(r[0])>=0]
 cam={};pairs=0;mode=set();damage=0;rolled=0;warn=0;stats={}
 for n,style,*fields in rows:
  if style=='roof0':cam[n]=fields[:2]
  if style=='roof1':assert cam[n]==fields[:2];pairs+=1
  if style=='forest':mode.add(int(fields[0]))
  if style=='touch':
   overlap,inv,active,touch=[v=='True' for v in fields]
   assert not touch or overlap and active and not inv
   damage+=touch;rolled+=overlap and inv and not touch;warn+=not active and overlap and not touch
 assert pairs==len(cam)>0 and mode=={0,1,2} and min(damage,rolled,warn)>0
 stats.update(matchedJumpFrames=pairs,billboardModes=sorted(mode),activeContactFrames=damage,immuneOverlapFrames=rolled,inactiveOverlapFrames=warn)
 save(H/'trace-check.json',stats);print(stats)
if __name__=='__main__':
 map_inputs()
 if (W/'capture/done.txt').exists():trace()
