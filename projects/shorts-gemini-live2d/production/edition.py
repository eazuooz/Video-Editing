"""Vertical recut from our native FHD demo sessions and the original narration master."""
from pathlib import Path
import json,hashlib,sys,os,subprocess,math,uuid,contextlib,tempfile
import numpy as np
import soundfile as sf
H=Path(__file__).resolve().parent
P=H.parent
R=P.parents[1]
G=R/'projects/gemini-live2d-wave'
L=G/'production/local/report-v1'
C=Path('D:/YamyamProduction/gemini-live2d-wave/report-v1/captures')
B=Path('D:/YamyamProduction')/P.name/'v1'
W,A,O,Q=(B/n for n in ('work','audio','output','review'))
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,d):p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ff(*args):
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-y','-threads','3',*map(str,args)],check=True)
def measure(p):
 s=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-vn','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,check=True).stderr.decode('utf8',errors='replace')
 return json.loads(s[s.rindex('{'):s.rindex('}')+1])
@contextlib.contextmanager
def reserve(phase):
 sys.path.insert(0,str(R/'production/batches/elden-ring-development-36-20261121'))
 from make_approved_voice_v2 import resource_guard,headroom
 g=resource_guard();g.OWNER=P.name;g.PROTOCOL='gemini-live2d-short-v1'
 def check(token=None):
  if reason:=g.busy_reason(own_token=token):raise RuntimeError(reason)
  if phase=='asr':
   free,use=headroom()
   if free<9216 or use>25:raise RuntimeError(f'ASR headroom: {free} MiB {use}%')
 check()
 worker=g.SingleWorker(path=W/'worker.json');worker.acquire()
 token=uuid.uuid4().hex;owned=False
 try:
  check()
  with g.LEASE.open('x',encoding='utf8') as f:json.dump(dict(owner=g.OWNER,protocol=g.PROTOCOL,token=token,**g.identity(),phase=phase,output=str(B)),f)
  owned=True;check(token)
  print(phase,'resource check passed',headroom(),flush=True)
  yield
 finally:
  if owned and g.LEASE.exists():
   record=read(g.LEASE)
   if g.ours(record) and record.get('token')==token:g.LEASE.unlink()
  worker.close()
def stamp(s):
 ms=round(s*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
def timeline():
 assert Path(tempfile.gettempdir()).resolve()==(B/'temp').resolve()
 voice=L/'voice/narration.wav'; proof=read(L/'edit/audio-review.json')
 assert sha(voice)==proof['voice'] and sha(M)==proof['music']
 audio,sr=sf.read(voice,dtype='float32');assert sr==24000 and audio.ndim==1
 cues=read(L/'edit/cues.json');segments=[];rows=[];waves=[];frame=0
 # Seconds are on the horizontal master (the original voice begins at 2s).
 # Cut only between complete sentences. Each boundary is inside the pause.
 groups=[('hook',1,2,2,7.08),('gap',12,15,34.32,45.38),('layers',9,11,24.24,34.32),
         ('controls',28,29,86.75,95.56),('mesh',52,55,167.20,178.14),
         ('buttons',36,37,113.96,120.26),('answer',41,42,129.53,135.48)]
 for key,first,last,a,b in groups:
  pick=cues[first-1:last];n=round((b-a)*60);si=round((a-2)*sr)
  take=audio[si:si+n*400].copy();assert len(take)==n*400
  assert a<=pick[0]['start'] and a+n/60>=pick[-1]['end']-.001
  seg=dict(key=key,first=first,last=last,sourceIn=a,sourceOut=a+n/60,sourceSample=si,firstFrame=frame,frames=n,voicePcmSha256=hashlib.sha256(take.tobytes()).hexdigest(),
           startDb=round(10*math.log10(float(np.mean(take[:240]**2))+1e-12),2),endDb=round(10*math.log10(float(np.mean(take[-240:]**2))+1e-12),2))
  segments.append(seg);waves.append(take)
  for c in pick:
   rows.append(dict(id=len(rows)+1,sourceCue=c['cue'],start=round(frame/60+c['start']-a,6),end=round(frame/60+c['end']-a,6),**{k:c[k].replace('\n',' ') for k in ('ko','en')}))
  frame+=n
 assert all(r['start']<r['end'] and (i==0 or r['start']>=rows[i-1]['end']-.00001) for i,r in enumerate(rows))
 sf.write(A/'narration.wav',np.concatenate(waves),sr,subtype='FLOAT')
 assert np.array_equal(sf.read(A/'narration.wav',dtype='float32')[0],np.concatenate(waves))
 for lang in ['ko','en']:
  (O/f'{P.name}.{lang}.srt').write_text(''.join(f"{r['id']}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r[lang]}\n\n" for r in rows),'utf8')
 save(H/'timeline.json',dict(frames=frame,seconds=frame/60,rate=60,sourceVoice=proof['voice'],sourceBgm=proof['music'],segments=segments,cues=rows))
 save(H/'script.json',dict(scenes=[dict(id='01',title='그림 한 장이 어떻게 윙크할까?',lines=[r['ko'] for r in rows])]))
 print(frame,frame/60,[(s['key'],s['startDb'],s['endDb']) for s in segments])
def mix():
 t=read(H/'timeline.json');dur=t['seconds'];n=t['frames']*800;voice=A/'narration.wav'
 vl=measure(voice);gain=-16-float(vl['input_i'])
 # Original continuous licensed music, no audio from any demo. Quiet original UI accents.
 fx=np.zeros(n,dtype='float32')
 for i,sec in [(0,3.44),(1,1.3),(1,7.85),(3,.57),(3,1.94),(3,3.15),(4,3.01),(5,2.63),(5,3.9),(6,2.32)]:
  at=t['segments'][i]['firstFrame']*800+round(sec*48000);x=np.arange(4800)/48000
  tone=np.sin(2*np.pi*((610 if i==1 else 940)*x+2000*x*x))*np.exp(-x*58)*np.minimum(1,x*800)
  fx[at:at+len(x)]+=.043*tone
 sf.write(A/'accents.wav',fx,48000,subtype='FLOAT')
 chain=(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,asplit=2[vo][key];'
 f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-15.67dB,atrim=end_sample={n},afade=t=in:d=0.18,afade=t=out:st={dur-.75}:d=.75[bg];'
 '[bg][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[duck];'
 f'[vo][duck][2:a]amix=inputs=3:normalize=0,atrim=end_sample={n},alimiter=limit=0.78:level=false:latency=true[mix]').replace('d=.75','d=0.75')
 ff('-i',voice,'-i',M,'-i',A/'accents.wav','-filter_complex',chain,'-map','[mix]','-c:a','pcm_f32le',A/'mix.wav')
 assert sf.info(A/'mix.wav').frames==n
 correction=0
 for _ in range(3):
  ff('-i',A/'mix.wav','-af',f'volume={correction}dB','-c:a','aac','-b:a','192k',A/'sound.m4a')
  final=measure(A/'sound.m4a')
  if float(final['input_tp'])<=-1.5:break
  correction+=-1.85-float(final['input_tp'])
 assert float(final['input_tp'])<=-1.5
 save(Q/'levels.json',dict(narration=vl,gain=gain,correction=correction,final=final,aac=sha(A/'sound.m4a')))
 print('Integrated and peak',final['input_i'],final['input_tp'])
if __name__=='__main__':
 timeline()
 with reserve('sound-mix'):mix()
