"""Hash-bound technical QA. Measurements are not recorded as human listening."""
from pathlib import Path
from difflib import SequenceMatcher
import hashlib,json,math,re,subprocess
import numpy as np
import av
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';E=L/'edit';Q=L/'qa';Q.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def cmd(args):
 p=subprocess.run(list(map(str,args)),cwd=R,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace')[-6000:])
 return p.stdout
def pcm(p):return np.frombuffer(cmd(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','16000','-f','f32le','-']),dtype='<f4')
def db(a):return float(20*np.log10(max(np.sqrt(np.mean(np.square(a,dtype=np.float64))),1e-10)))
m=read(P/'project.json');timeline=read(E/'final-timeline.json');caps=read(E/'caption-layout.json')['rows'];timing=read(L/'narration/indie-publishing-trap.timing.json')
clean=R/m['paths']['videoClean'];captioned=R/m['paths']['videoBurnedCaptions'];voice=R/m['paths']['narration']
assert all(0<=r['box']['x'] and r['box']['x']+r['box']['w']+17<=1920 and r['box']['y']+r['box']['h']+17<=1080 for r in caps),'Caption box exceeds safe frame'
assert all(2<=len(r['ko'].split())<=10 and len(r['ko'].splitlines())<=2 for r in caps),'Caption clause rule'
assert caps[-1]['end']<=timeline['duration']-10,'Caption enters original membership ending'
inputs={'clean':sha(clean),'captioned':sha(captioned),'voice':sha(voice),'stem':sha(E/'narration-stem.wav'),'captions':sha(E/'caption-layout.json')}
prior=Q/'technical-report.json'
if prior.exists() and read(prior).get('inputs')==inputs:print('Current technical report already exists');raise SystemExit
integrity=[]
for p in [clean,captioned]:
 cmd(['ffmpeg','-v','error','-xerror','-threads','4','-i',p,'-map','0:v','-map','0:a','-f','null','-'])
 probe=json.loads(cmd(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]));v=next(x for x in probe['streams'] if x['codec_type']=='video');a=next(x for x in probe['streams'] if x['codec_type']=='audio')
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',timeline['frames']),v
 assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
 pts=np.array([float(x) for x in cmd(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',p]).decode().splitlines() if x.strip()]);pts.sort()
 assert len(pts)==timeline['frames'] and abs(pts[0])<.0001 and np.max(np.abs(np.diff(pts)-1/60))<.00001
 assert abs(float(probe['format']['duration'])-timeline['duration'])<.08
 integrity.append({'file':p.relative_to(R).as_posix(),'decode':'passed','frames':len(pts),'duration':probe['format']['duration'],'videoPts':'unique continuous 1/60 spacing','audio':a})
 print('Decode/PTS passed',p.name,flush=True)
mix=pcm(E/'final-mix.m4a');final=pcm(captioned);clean_a=pcm(clean)
assert np.array_equal(mix,final) and np.array_equal(final,clean_a),'AAC stream changed in video mux'
src=pcm(voice);stem=pcm(E/'narration-stem.wav');g=read(Q/'audio-report.json')['constantGainsDb']['voice']
windows=[];flags=[];joins=[]
for e in timing['entries']:
 levels=[]
 for t in np.arange(e['start'],e['end']-.399,.1):
  i=round(t*16000);k=i+32000;a=src[i:i+6400];b=stem[k:k+6400];c=final[k:k+6400]
  if len(a)!=6400:continue
  levels.append({'t':round(t+2,3),'sourceDbfs':db(a),'stemDbfs':db(b),'finalDbfs':db(c),'sourceToStemGainDb':db(b)-db(a)})
 lv=np.array([x['sourceDbfs'] for x in levels]);peak=float(lv.max());active=lv>=peak-25;median=float(np.median(lv[active]));selected=[x for x,v in zip(levels,active) if v]
 deviations=[abs(x['sourceToStemGainDb']-g) for x in selected];assert max(deviations,default=0)<.02,('Unexpected speech gain change',e['index'])
 # Flag sustained within-paragraph lows; no automatic deletion or claim that
 # a low syllable is silence. Keep complete sentence context for the reviewer.
 below=[x['sourceDbfs']<median-6 for x in levels];start=None
 for i,low in enumerate(below+[False]):
  if low and start is None:start=i
  if not low and start is not None:
   if i-start>=5:flags.append({'paragraph':e['index'],'scene':e['scene_id'],'start':levels[start]['t'],'end':levels[i-1]['t']+.4,'paragraphText':e['text'],'status':'contextual-listening-pending','mixGainStable':True})
   start=None
 final_deltas=[x['finalDbfs']-x['stemDbfs'] for x in selected]
 joins.append({'paragraph':e['index'],'scene':e['scene_id'],'speechMedianDbfs':median,'stemMedianDbfs':median+g,'maxGainErrorDb':max(deviations,default=0),'minimumMixVsStemDb':min(final_deltas,default=0)})
 windows.extend(levels)
join_flags=[{'beforeParagraph':a['paragraph'],'afterParagraph':b['paragraph'],'differenceDb':b['speechMedianDbfs']-a['speechMedianDbfs'],'status':'contextual-listening-pending'} for a,b in zip(joins,joins[1:]) if abs(b['speechMedianDbfs']-a['speechMedianDbfs'])>=3]
save(Q/'level-continuity.json',{'inputs':inputs,'method':'400ms RMS windows every100ms; paragraph voice median gate peak-25dB; source shifted2s to stem/mix','constantGainDb':g,'sourceToStemConstantGainVerified':True,'paragraphs':joins,'suspectRanges':flags,'joinFlags':join_flags,'windows':windows,'humanListening':False,'status':'technical-gain-preservation-passed; contextual-listening-pending' if flags or join_flags else 'technical-gain-preservation-passed; human-listening-pending'})
# One midpoint for every cue, every cut, and every explanation reveal interval.
jobs=read(L/'visual-jobs.json')['jobs'];samples=[]
for c in caps:samples.append({'frame':round((c['start']+c['end'])/2*60),'label':f"caption {c['id']} / scene {c['scene']}"})
for s in timeline['segments']:
 for t in [s['start'],s['start']+.15,s['end']-.03]:samples.append({'frame':max(0,min(timeline['frames']-1,round(t*60))),'label':s['kind']+' '+str(s.get('scene',''))})
for j in jobs:
 origin=2+j['startFrame']/60+(j['moving'][2] if j['moving'] else 0)
 for t in j['diagram']['cueTimes']:
  for d in [.3,.65]:samples.append({'frame':min(timeline['frames']-1,round((origin+t+d)*60)),'label':'reveal '+j['id']})
dedup={}
for x in samples:dedup.setdefault(x['frame'],[]).append(x['label'])
frames=sorted(dedup);directory=Q/'frames';directory.mkdir(exist_ok=True)
# One sequential decode avoids FFmpeg expression recursion limits with
# hundreds of irregular caption/reveal samples. No repeated frame seeking.
wanted={n:i+1 for i,n in enumerate(frames)};seen=set()
with av.open(str(captioned)) as container:
 stream=container.streams.video[0];stream.codec_context.thread_count=4
 for n,frame in enumerate(container.decode(stream)):
  if n in wanted:
   frame.to_image().save(directory/f'frame-{wanted[n]:04d}.jpg',quality=93)
   seen.add(n)
assert seen==set(frames),'Missing decoded inspection frame'
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',19);sheets=[]
for base in range(0,len(frames),9):
 sheet=Image.new('RGB',(1920,1170),'#17241d');draw=ImageDraw.Draw(sheet)
 for off,frame in enumerate(frames[base:base+9]):
  im=Image.open(directory/f'frame-{base+off+1:04d}.jpg');assert im.size==(1920,1080)
  x=(off%3)*640;y=(off//3)*390;sheet.paste(im.resize((640,360)),(x,y));draw.text((x+7,y+361),f'{frame/60:.2f}s  '+dedup[frame][0],font=font,fill='white')
 name=Q/f'contact-{base//9+1:02}.jpg';sheet.save(name,quality=88);sheets.append(name.relative_to(R).as_posix())
save(Q/'visual-frame-index.json',{'masterSha256':inputs['captioned'],'samples':[{'file':f'frames/frame-{i+1:04d}.jpg','frame':n,'seconds':n/60,'reasons':dedup[n]} for i,n in enumerate(frames)],'contactSheets':sheets,'actuallyViewed':False})
save(prior,{'inputs':inputs,'integrity':integrity,'identicalDecodedAudioInBothVideoFiles':True,'captionCount':len(caps),'captionBoxesWithinFrame':all(0<=r['box']['x'] and r['box']['x']+r['box']['w']<=1920 and r['box']['y']+r['box']['h']<=1080 for r in caps),'noNarrationOrCaptionsInMembership':caps[-1]['end']<=timeline['duration']-10,'sampleCount':len(frames),'levelFlags':len(flags),'humanListening':False,'visualInspection':'pending; contact sheets generated'})
print('Technical QA complete; inspect',len(sheets),'sheets and',len(flags),'audio ranges',flush=True)
