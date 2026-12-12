from film import *
import shutil
def ff(*args):
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-xerror','-threads','3',*map(str,args)],check=True)
def measure(file):
 msg=subprocess.run(['ffmpeg','-hide_banner','-i',str(file),'-vn','-af','loudnorm=print_format=json','-f','null','-'],check=True,capture_output=True).stderr.decode('utf8',errors='replace')
 return json.loads(msg[msg.rindex('{'):msg.rindex('}')+1])
def sound(k):
 ep=read(H/f'timeline-{k}.json');n=ep['frames']*800
 voice=A/f'{k}-voice.wav';mix=A/f'{k}-mix.wav';m4=A/f'{k}.m4a'
 l=measure(voice);gain=-16-float(l['input_i'])
 a=np.zeros(n,dtype='float32')
 if k=='09':
  for i,c in enumerate(ep['cues']):
   for sec in range(c['count']//60):
    busy=i in [1,5,8] or (i==10 and sec>=math.ceil(c['count']/120))
    ticks=8 if busy else 4
    for j in range(ticks):
     onset=(c['start']+60*sec)*800+j*48000//ticks
     note=[60,64,67,72,71,67,64,62][j if busy else j*2]
     hz=440*2**((note-69)/12);x=np.arange(min(22000,n-onset))/48000
     v=sum(g*np.sin(2*np.pi*hz*m*x)*np.exp(-x*(6+m*3)) for m,g in [(1,1),(2.002,.42),(3.008,.22),(4.013,.1)])
     a[onset:onset+len(x)]+=(.068 if busy else .055)*v*np.minimum(1,x*620)*np.minimum(1,(x[-1]-x)*200)
 for i in ([] if k=='09' else [2,6,len(ep['cues'])-1]):
  c=ep['cues'][i];t=(c['start']+round(c['count']*(.56 if (k,i)==('01',11) else .42 if k=='04' and i in (11,15) else .08)))*800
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
def asr():
 target=Q/'readback-v2';chunks=target/'chunks';chunks.mkdir(exist_ok=True,parents=True)
 scenes=[]
 for k,ep in episodes.items():
  for j in [0,1]:
   key=f'{2*int(k)-1+j:02d}';p=chunks/f'{key}-scene.wav'
   if not j:shutil.copyfile(A/f'{k}-voice.wav',p)
   else:ff('-i',A/f'{k}.m4a','-c:a','pcm_f32le',p)
   scenes.append(dict(id=key,lines=[c['ko'] for c in read(H/f'timeline-{k}.json')['cues']]))
 save(target/'all.json',dict(scenes=scenes))
 manifest=H/'readback-manifest.json'
 save(manifest,dict(slug=P.name,paths=dict(script=str(target/'all.json')),tts=dict(outputDir=str(target),filenameStem='short',tailRatioThreshold=.12,tailDecayMsThreshold=70)))
 model=Path('C:/Users/1/.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots/41f01f3fe87f28c78e2fbf8b568835947dd65ed9')
 assert (model/'model.safetensors').exists()
 subprocess.run([sys.executable,'-u','-X','utf8',R/'qwen3-tts/review_project_narration.py','--project',P.name,'--manifest',str(manifest.relative_to(R)),'--model',str(model),'--device','cuda'],env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
 for s in read(target/'short.asr-review.json')['scenes']:print(s['scene'],s['similarity'],str(s['differences'])[:250])
def movie(k):
 ep=read(H/f'timeline-{k}.json')
 assert sha(A/f'{k}.m4a')==read(H/f'levels-{k}.json')['aac']
 ts=['clean','captioned']
 assert not any((O/k/(s+'.mp4')).exists() for s in ts)
 filters=('[0:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,split=2[all][sub];'
 '[all]crop=1080:1920:0:0,split=2[clean][base];[sub]crop=1080:240:0:1920[box];[base][box]overlay=x=0:y=1480[captioned]')
 opts=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-y','-filter_complex_threads','4','-f','rawvideo','-pix_fmt','rgb24','-s','1080x2160','-framerate','60','-i','pipe:0','-i',str(A/f'{k}.m4a'),'-filter_complex',filters]
 for s in ts:
  opts+=['-map','['+s+']','-map','1:a:0','-c:v','libx264','-threads','5','-crf','16','-preset','veryfast','-g','120','-bf','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-video_track_timescale','60000','-movflags','+faststart',str(W/f'{k}-{s}.mp4')]
 with subprocess.Popen(opts,stdin=subprocess.PIPE) as proc:
  try:
   for i,c in enumerate(ep['cues']):
    print(k,i,c['start'],flush=True)
    for j in range(c['count']):proc.stdin.write(memoryview(compose(k,i,c,j)))
    label.cache_clear()
  finally:proc.stdin.close()
  assert proc.wait()==0
 for s in ts:(W/f'{k}-{s}.mp4').rename(O/k/f'{s}.mp4')
if __name__=='__main__':
 for action in sys.argv[1:]:
  with reserve(action):
   if action=='sound':
    for k in episodes:sound(k)
   elif action=='asr':asr()
   elif action=='all':
    for k in episodes:movie(k)
   else:movie(action)
