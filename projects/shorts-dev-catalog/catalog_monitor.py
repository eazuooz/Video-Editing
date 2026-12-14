"""Assemble lossless listening copies in script order. No normalization or silence trimming."""
from narrate import *
import wave
def build(n):
 assert 52<=n<=204 and n in scope
 p,h=locked(n);v=verify(n,h);sig=sha(proofpath(n,h));root=Q/f'{n:03}'/('monitor-'+sig[:20])
 rows=v['items'];assert len(rows)==len(p['lines'])
 raw=[];pos=0;order=[]
 for i,chunk in enumerate(rows,1):
  assert chunk['id']==i
  f=A/f'{n:03}'/chunk['file'];assert sha(f)==chunk['sha256']
  with wave.open(str(f)) as wav:
   assert wav.getparams()[:3]==(1,2,24000) and wav.getnframes()==chunk['samples']
   data=wav.readframes(chunk['samples'])
   assert len(data)==chunk['samples']*2
   raw.append(data)
   order.append(dict(id=i,start=pos,end=pos+len(data)//2))
   pos+=len(data)//2
   if i!=len(rows):
    raw.append(bytes(12000));pos+=6000
 raw=b''.join(raw)
 assert pos==v['samples']+6000*(len(rows)-1) and len(raw)==pos*2
 root.mkdir(exist_ok=True,parents=True);dest=root/'line-monitor.wav'
 if not dest.exists():
  with dest.open('xb')as out:
   with wave.open(out,'wb')as wf:
    wf.setparams((1,2,24000,0,'NONE','not compressed'));wf.writeframes(raw)
 with wave.open(str(dest)) as check:assert check.readframes(check.getnframes())==raw
 starts=[u/24000 for u in range(0,pos,240000)]
 r=dict(plan=h,voice=sig,monitor=sha(dest),starts=starts,segments=order,betweenTakes=6000,rate=24000,processed=False,heard=False)
 proof=root/'inputs.json'
 assert not proof.exists() or read(proof)==r
 store(proof,r);print(dest.as_posix(),starts,sha(proof))
if __name__=='__main__':
 n=int(sys.argv[1])
 with reserve(f'review-lines-{n:03}'):build(n)
