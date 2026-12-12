from prep import *
from master import M,measure,ff
H=Z
def sound(k):
 ep=read(H/f'timeline-{k}.json');n=ep['frames']*800
 voice=A/f'{k}-voice.wav';mix=A/f'{k}-mix.wav';m4=A/f'{k}.m4a'
 l=measure(voice);gain=-16-float(l['input_i'])
 a=np.zeros(n,dtype='float32')
 if k=='09':
  ranges=[]
  for c in ep['cues']:
   if c['kind']=='unity':ranges.append((int(c['stage']),c))
   elif c['offset']==0:ranges.append((20+c['block'],dict(c,count=c['span'])))
  assert sum(c['count']//60 for _,c in ranges)==ep['frames']//60
  for i,c in ranges:
   for sec in range(c['count']//60):
    busy=(i>=20 and (sec>=5 if i!=22 else sec<6)) or i in [3,5,9]
    if i==6 and sec==c["count"]//60-1:continue
    ticks=8 if busy else 4
    for j in range(ticks):
     onset=(c['start']+60*sec)*800+j*48000//ticks
     note=[60,64,67,72,71,67,64,62][j if busy else j*2]
     hz=440*2**((note-69)/12);x=np.arange(min(22000,n-onset))/48000
     v=sum(g*np.sin(2*np.pi*hz*m*x)*np.exp(-x*(6+m*3)) for m,g in [(1,1),(2.002,.42),(3.008,.22),(4.013,.1)])
     a[onset:onset+len(x)]+=(.068 if busy else .055)*v*np.minimum(1,x*620)*np.minimum(1,(x[-1]-x)*200)
 for i in ([] if k=='09' else [i for i,c in enumerate(ep['cues']) if c['stage'] in ('2','4','6') and c['ordinal']==0]):
  c=ep['cues'][i];t=(c['start']+round(c['count']*(.56 if (k,int(c['stage']))==('01',11) else .42 if k=='04' and int(c['stage']) in (11,15) else .08)))*800
  x=np.arange(5900)/48000;f=390 if k=='04' and i>8 else 710+21*i
  a[t:t+len(x)]=.055*np.sin(2*np.pi*x*(f+700*x))*np.exp(-x*36)*np.minimum(1,x*520)
 sf.write(A/f'{k}-fx.wav',a,48000,subtype='FLOAT')
 filters=(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,asplit=2[vo][key];'
 f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={-90 if int(k)==9 else -15.67}dB,atrim=end_sample={n},afade=t=in:d=0.18,afade=t=out:st={n/48000-.75}:d=0.75[bg];'
 '[bg][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[duck];'
 f'[vo][duck][2:a]amix=inputs=3:normalize=0,atrim=end_sample={n},alimiter=limit=0.78:level=false:latency=true[mix]')
 ff('-i',voice,'-stream_loop','-1','-ss',str((int(k)-1)*9),'-i',M,'-i',A/f'{k}-fx.wav','-filter_complex',filters,'-map','[mix]','-c:a','pcm_f32le',mix)
 assert sf.info(mix).frames==n
 corr=0
 for _ in range(3):
  ff('-i',mix,'-af',f'volume={corr}dB','-c:a','aac','-b:a','192k',m4)
  final=measure(m4)
  if float(final['input_tp'])<=-1.5:break
  corr+=-1.85-float(final['input_tp'])
 assert float(final['input_tp'])<=-1.5
 save(H/f'levels-{k}.json',dict(narration=l,voice=sha(voice),music=sha(M),gainDb=gain,correction=corr,final=final,aac=sha(m4)))
 print(k,'LUFS',final['input_i'],'dBTP',final['input_tp'])
