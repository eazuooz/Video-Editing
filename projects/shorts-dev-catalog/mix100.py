"""Blind recognition and level checks of the 100 AAC, including every join and pause."""
import soundfile as sf
import numpy as np
import edit100_v2 as edition
edition.configure()
from edit100_v2 import *
key=qa.name.removeprefix('edition-')
sha_inputs=sha(qa/'inputs.json')
from speech_review import clean,model
import wave

def rms(v):return float(10*np.log10(max(1e-10,np.mean(v.astype(np.float64)**2))))

def check_mix():
 assert sha(qa/'inputs.json')==sha_inputs and pins==read(qa/'inputs.json')
 rendered=read(qa/'encoded.json')
 pin=read(qa/'levels.json')
 assert sha(media/'master.m4a')==pin['aac'] and rendered['plan']==h
 assert rendered['source']==sha(P/'edit100_v2.py')
 wav=qa/'listen-24k.wav'
 rec=read(qa/'listening-source.json')
 assert rec['pcm']==sha(wav) and rec['file']==sha(dest/'captioned.mp4')
 assert rec['source']==sha(P/'listen100.py') and rec['aac']==pin['aac']
 with wave.open(str(wav)) as audio:
  assert audio.getframerate()==24000 and audio.getnchannels()==1 and audio.getsampwidth()==2
  data=audio.readframes(audio.getnframes())
 assert len(data)==timeline['frames']*800
 root=qa/'mix-readback'
 audit=root/'audit.json'
 if audit.exists():
  doc=read(audit)
  assert doc['audio']==pin['aac'] and all(sha(root/n)==v for n,v in doc['files'].items())
  print('Reusing complete readback',sha(audit));return
 report=root/'mix.asr-review.json'
 manifest=P/'voice-settings'/('100-final-'+key+'.json')
 script=root/'input.json';chains=[]
 (root/'chunks').mkdir(parents=True,exist_ok=True)
 voice,sr=sf.read(media/'voice.wav',dtype='float64')
 assert sr==24000 and sha(media/'voice.wav')==pin['voice']
 records=[];offset=0
 for c in cues:
  start=c['start']*400;end=start+c['count']*400
  assert start==offset
  offset=end
  scene='m%03d'%c['id'];chains.append(dict(id=scene,lines=['']))
  path=root/'chunks'/(scene+'-scene.wav')
  packet=data[2*start:2*end]
  if not path.exists():
   with path.open('xb') as file:
    with wave.open(file,'wb') as w:
     w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes(packet)
  with wave.open(str(path)) as w:assert w.readframes(w.getnframes())==packet
  mix=np.frombuffer(packet,'<i2').astype('float64')/32768
  v=voice[start:end]
  # Use the same speech-active windows in both tracks, excluding quiet pauses.
  count=len(v)//480
  speech=v[:count*480].reshape(count,480)
  combined=mix[:count*480].reshape(count,480)
  active=10*np.log10(np.mean(speech**2,axis=1)+1.e-10)
  mask=active>max(-48,active.max()-25)
  gain=float(np.sum(v*mix)/np.sum(v*v))
  residual=mix-gain*v
  snr=rms(speech[mask]*gain)-rms(residual[:count*480].reshape(count,480)[mask])
  level=rms(combined[mask])
  join=None
  if start:
   transition=np.frombuffer(data[2*(start-480):2*(start+480)],'<i2').astype('float64')/32768
   join=round(float(max(abs(np.diff(transition)))),5)
  records.append(dict(scene=scene,audio=sha(path),frames=[c['start'],end//400],
   voiceOverResidual=round(snr,3),activeDb=round(level,3),joinMaxStep=join,peak=round(float(max(abs(mix))),5)))
 assert 2*offset==len(data)
 store(script,dict(scenes=chains))
 store(manifest,dict(slug=P.name,paths=dict(script=script.as_posix()),tts=dict(outputDir=root.as_posix(),filenameStem='mix',tailRatioThreshold=.07,tailDecayMsThreshold=70)))
 runner=R/'qwen3-tts/review_project_narration.py'
 if not report.exists():
  assert model.is_dir()
  with reserve('asr'):
   assert sha(media/'master.m4a')==pin['aac'] and not report.exists()
   subprocess.run([sys.executable,'-B','-u','-X','utf8',runner,'--project',P.name,'--manifest',manifest.relative_to(R),'--device','cuda','--model',model],env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
 result=read(report)
 assert result['complete'] and result['sceneCount']==len(cues)
 files={p.name:sha(p)for p in [report,script]}
 for l,r,t in zip(plan['lines'],records,result['scenes'],strict=True):
  src=root/'asr'/(r['scene']+'.json')
  item=read(src)
  assert item['audio_sha256']==t['audio_sha256']==r['audio']
  assert item['scene']==t['scene']==r['scene']
  files[src.relative_to(root).as_posix()]=sha(src)
  r.update(text=item['text'],same=clean(l['ko'])==clean(item['text']))
  if not r['same']:print(l['id'],r['text'])
 store(audit,dict(audio=pin['aac'],copy=sha(wav),plan=h,frames=timeline['frames'],files=files,method=sha(Path(__file__)),manifest=sha(manifest),runner=sha(runner),records=records,humanListening=False))
 print(len(records),'mix units',sha(audit))
if __name__=='__main__':check_mix()
