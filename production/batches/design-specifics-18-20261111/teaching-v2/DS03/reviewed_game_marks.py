"""Attach inspected attention regions only to the intended, witnessed excerpts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import HERE,load,save,sha

# A reviewed region is not automatically applied to every appearance of a game.
# Most are shown only during the narrated slow revisit. DS06 deliberately keeps
# waits and discovery at 1x; the source clock and audio remain unchanged.
SCENES={
 'DS03':{'celeste':['07'],'metroid':['10']},
 'DS04':{'finalFight':['01'],'armsRibbon':['08'],'iceborne':['16']},
 'DS05':{'mario64Later':['01'],'trackmania':['08'],'kirby':['09'],'rayman':['11']},
 'DS06':{'sonic':['06'],'luigi':['09']},
}

def attach(ep,rows,registry):
 p=HERE/ep/'game-mark-review-20261211.json'
 review=load(p);applied=[];skipped=[]
 assert review['actualSourceCompositeReviewed'] and not review['humanViewed']
 for record in review['records']:
  key=record['source'];assert record['sourceSha256']==registry[key]['sha256']
  if not record['reviewPassed']:continue
  a,b=record['range'];matches=[]
  for index,row in enumerate(rows):
   if row['kind']!='game' or row['source']!=key or row['scene'] not in SCENES[ep].get(key,[]):continue
   if ep!='DS06' and row['rate']==1:continue
   start=row['offset'];end=start+row['frames']/60*row['rate']
   if not(start<=a and b<=end+.00001):continue
   # Never flash an attention region for less than half a second of output.
   if (b-a)/row['rate']<.5:continue
   mark=[key,a,b,*record['box']]
   row.setdefault('marks',[]).append(mark)
   row.setdefault('markEvidence',[]).append(dict(path=str(p),sha256=sha(p),meaning=record['meaning'],sourceRange=[a,b]))
   matches.append(index)
   applied.append(dict(rowIndex=index,scene=row['scene'],source=key,sourceRange=[a,b],rate=row['rate'],outputDuration=(b-a)/row['rate'],meaning=record['meaning']))
  if not matches:skipped.append(dict(source=key,reason='No intended selected row contains this entire inspected interval at the permitted rate and minimum visible duration.'))
 save(HERE/'local'/ep/'game-mark-selection.json',dict(episode=ep,reviewSha256=sha(p),applied=applied,skipped=skipped,
  sourceFramesUnchanged=True,finalEncodedReviewed=False,humanViewed=False))
