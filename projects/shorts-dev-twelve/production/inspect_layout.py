from film import *
from collections import Counter
def dry():
 count=0
 for k,ep in episodes.items():
  for c in ep['cues']:
   s=c['ko'];f=font(49,False);count+=1
   cuts=[s.split()[:j] for j in range(1,len(s.split()))]
   lengths=[max(f.getlength(' '.join(x)),f.getlength(' '.join(s.split()[len(x):]))) for x in cuts]
   if min(lengths,default=0)>900:print('long',k,s)
   assert len(c['tag']) and len(c['en']) and len(c['ko'])
  assert max(font(70).getlength(x) for x in [ep['top'],ep['bot']])<896
 print(count,cat('puzzled').size,cat('relief').size,sha(M))
if __name__=='__main__':dry()
