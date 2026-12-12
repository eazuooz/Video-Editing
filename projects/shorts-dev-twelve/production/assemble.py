from deliver import *
from endings import apply_replacements
def prelim():
 cfg=read(A/'id.json')
 assert cfg['lines']==sha(H/'lines.txt')
 for ep in episodes.values():
  for c in ep['cues']:
   src=A/(c['key']+'.wav')
   assert src.exists()
   x,sr=sf.read(src)
   assert sr==24000 and .4<len(x)/sr<8 and x.ndim==1
   tail=float(np.sqrt(np.mean(x[-1200:]**2))/(np.sqrt(np.mean(x**2))+1e-8))
   if tail>.25:print('check tail',c['key'],round(tail,2))
def mapshots():
 for k in episodes:
  prepare(k)
  for i in range(len(episodes[k]['cues'])):
   label(k,i)
 sheet()
if __name__=='__main__':
 assert (H/'voice-proof.json').exists()
 prelim()
 apply_replacements()
 mapshots()
 capture(True)
 for k in episodes:preview(k)
 sheet()
