"""Source-backed FHD60 edit, complete word-aligned bilingual captions, review delivery."""
from pathlib import Path
import argparse,json,math,hashlib,subprocess,sys,os
import soundfile as sf
import numpy as np
P=Path(__file__).resolve().parents[1];R=P.parents[1];W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');E=W/'edit';V=W/'voice';E.mkdir(exist_ok=True)
sys.path.insert(0,str(R/'projects/animation-breaking-down-attack-animations/production/grid-v1'))
import caption_pipeline as cp
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ff(args,key):
 with (E/(key+'.log')).open('wb')as f:q=subprocess.run(['ffmpeg','-y','-hide_banner','-nostdin','-filter_threads','1','-filter_complex_threads','1',*map(str,args)],cwd=E,stdout=f,stderr=f)
 if q.returncode:raise RuntimeError((E/(key+'.log')).read_text('utf8',errors='replace')[-2400:])
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def enc():return ['-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-g','120','-bf','0','-r','60','-pix_fmt','yuv420p','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
FONT="C\\:/Windows/Fonts/malgunbd.ttf"
NATIVE_TITLES={
 'overview':'셰이더가 만드는 한 장면', 'surface':'같은 캐릭터 · 위치와 색이 화면으로', 'solid':'Pixel Shader (픽셀 셰이더) · 한 가지 색으로 채우기',
 'vertices':'Vertex (정점) · 실제 캐릭터를 이루는 점', 'mesh':'Mesh (메시) · 정점을 잇는 삼각형', 'skinning':'Skinning (스키닝) · 뼈대와 함께 움직이는 표면', 'weights':'Bone Weights (뼈 가중치) · 뼈마다 다른 영향',
 'uv':'UV Coordinates (UV 좌표) · 텍스처를 읽는 위치','normal':'Normal (법선) · 표면 방향과 빛의 관계', 'effects':'Dissolve (디졸브) · 무늬에 따라 픽셀 버리기',
 'occlusion':'깊이 검사를 끈 경우 · 벽 뒤의 다리가 앞으로', 'depth':'Depth (깊이) · 화면마다 표면의 거리 관계', 'interior':'Interior Mapping (인테리어 매핑) · 평평한 창문 안의 방',
 'water_render':'Compute Shader (컴퓨트 셰이더) · 높이표가 물결로','postprocess':'Post-processing (후처리) · 완성 화면을 다시 읽기',
 'order_far':'먼 물체부터 그린 결과 · 깊이 검사 켜짐','order_near':'가까운 물체부터 그린 결과 · 깊이 검사 켜짐'}
def native_prepare():
 out=E/'prepared';out.mkdir(exist_ok=True);reports=[]
 for name,title in NATIVE_TITLES.items():
  source=W/'unity-motion'/(name+'.mp4');dest=out/(name+'.mp4');txt=E/(name+'-title.txt');txt.write_text(title,encoding='utf8')
  spec={'source':sha(source),'title':title,'headerHeight':160,'fontSize':48};receipt=dest.with_suffix('.json')
  if not(dest.exists()and receipt.exists()and read(receipt)==spec):
   vf=f"drawbox=x=0:y=0:w=1920:h=160:color=black:t=fill,drawtext=fontfile='{FONT}':textfile='{txt.name}':x=96:y=48:fontsize=48:fontcolor=0xe8cf83"
   ff(['-threads','2','-i',source,'-vf',vf,'-an',*enc(),dest],'prepare-'+name);save(receipt,spec)
  reports.append({'mode':name,'sourceSha256':sha(source),'preparedSha256':sha(dest),'headerOnly':True})
 save(E/'prepared-native-ledger.json',reports)
 # A readable magnification from the exact same native source frame; no invented percentage.
 source=W/'tlou-compile-20-80.mp4';dest=out/'game-loading.mp4'
 title=E/'loading-title.txt';title.write_text('설치는 끝났는데, 셰이더는 왜 다시 준비할까?',encoding='utf8')
 subtitle=E/'loading-detail.txt';subtitle.write_text('같은 화면 오른쪽 아래 확대',encoding='utf8')
 spec={'source':sha(source),'main':[320,120,1280,720],'magnificationCrop':[1600,1010,300,70],'magnificationOutput':[1120,720,600,140]};receipt=dest.with_suffix('.json')
 if not(dest.exists()and receipt.exists()and read(receipt)==spec):
  filt=f"[0:v]split=2[full][zoom];[full]scale=1280:720:flags=lanczos,pad=1920:1080:320:120:black[base];[zoom]crop=300:70:1600:1010,scale=600:140:flags=lanczos[z];[base][z]overlay=1120:720,drawbox=x=1117:y=717:w=606:h=146:color=0xf39a4b:t=3,drawtext=fontfile='{FONT}':textfile='{title.name}':x=96:y=45:fontsize=48:fontcolor=0xe8cf83,drawtext=fontfile='{FONT}':textfile='{subtitle.name}':x=1120:y=670:fontsize=30:fontcolor=0xf39a4b[v]"
  ff(['-threads','2','-i',source,'-filter_complex',filt,'-map','[v]','-an',*enc(),dest],'prepare-loading');save(receipt,spec)
 print('Prepared',len(reports),'native scenes and the independently sourced loading excerpt',flush=True)

ALIASES={'gpu':'지피유','cpu':'씨피유','pc':'피씨','api':'에이피아이','유브이':'유브이','uv':'유브이','버텍스':'버텍스','vertex':'버텍스','pso':'피에스오','dxil':'디엑스아이엘','spirv':'스피어브이','셰이더':'쉐이더','프래그먼트':'프래그먼트','얼리제트':'얼리제트','얼리젯':'얼리제트','earlyz':'얼리제트'}
def timing():
 raw=read(V/'narration.timing.json');groups=read(P/'production/caption-units.json')['groups'];scenes=[];cues=[];reviews=[];font=cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500);bold=cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
 for entry,g in zip(raw['entries'],groups,strict=True):
  sid=g['id'];assert entry['scene_id']==sid;wav=V/'chunks'/(sid+'-scene.wav');dur=sf.info(wav).duration;proof=read(V/'asr'/(sid+'.json'));assert proof['audio_sha256']==sha(wav)
  words=[];last=0
  for w in proof['words']:
   a,b=w['timestamp'];a=max(last,a or 0);b=min(dur,b if b is not None else dur)
   if b>a+.0001:words.append({'text':w['text'],'timestamp':[a,b]});last=b
  text=' '.join(u['ko']for u in g['units']);beg,end,quality=cp.align_characters(text,words,dur,ALIASES,.93);offset=0;start=2+entry['start']
  for j,u in enumerate(g['units']):
   n=len(cp.normalized(u['ko'],ALIASES));aa=start+beg[offset];bb=start+end[offset+n-1];offset+=n
   row={'cue':len(cues)+1,'scene':sid,'sentence':u['sentence'],'unit':j,'start':round(aa,2),'end':round(bb,2),'ko':u['ko'],'en':u['en'],'twoLineReason':u.get('twoLineReason'),'emphasis':{'ko':None,'en':None}}
   for lang in ['ko','en']:
    wrapped=cp.wrap(row[lang],font);assert wrapped,(sid,j,lang);row[lang]='\n'.join(wrapped);cp.geometry(row[lang],font,bold)
   cues.append(row)
  scenes.append({'id':sid,'start':start,'duration':dur,'startFrame':round(start*60),'sentenceStarts':[min(c['start']for c in cues if c['scene']==sid and c['sentence']==j)for j in range(max(u['sentence']for u in g['units'])+1)],'unitStarts':[c['start']for c in cues if c['scene']==sid]})
  reviews.append({'scene':sid,'audioSha256':sha(wav),**quality})
 total=math.ceil((2+raw['duration_seconds'])*60)+600
 for i,s in enumerate(scenes):s['endFrame']=scenes[i+1]['startFrame']if i+1<len(scenes)else total-600;s['frames']=s['endFrame']-s['startFrame']
 for i,c in enumerate(cues):assert c['end']>c['start']and(i==0 or c['start']>=cues[i-1]['end']-.001),(i,c)
 for lang in ['ko','en']:
  (E/f'captions.{lang}.srt').write_text(''.join(f"{c['cue']}\n{cp.srt_stamp(c['start'])} --> {cp.srt_stamp(c['end'])}\n{c[lang]}\n\n"for c in cues),encoding='utf8')
  (E/f'captions.{lang}.ass').write_text(cp.ass_header('Malgun Gothic')+''.join(cp.ass_events(c,cp.geometry(c[lang],font,bold),lang)for c in cues),encoding='utf8')
 save(E/'cues.json',cues);save(E/'timing.json',{'scenes':scenes,'totalFrames':total,'seconds':total/60,'captionAlignment':reviews,'allTextRetained':True});print('Bound',len(cues),'cues to',total/60,'seconds',flush=True)

def visuals(plan_only=False):
 t=read(E/'timing.json');cuts=[];fps=60;branding=R/'projects/animation-assigning/production/local/grid-v1/edit'
 def add(key,kind,name,frames,offset=0,reason=None):
  assert frames>0,(key,frames)
  dirs={'native':E/'prepared','game':E/'prepared','diagram':W/'diagrams','graphic':E/'graphics','unity-still':W/'unity-review-v2','brand':branding}
  suffix='.png'if kind in ['graphic','unity-still']else'.mp4';source=dirs[kind]/(name+suffix);assert source.exists(),source
  cuts.append({'key':key,'kind':kind,'source':str(source),'frames':frames,'sourceIn':offset,'reason':reason or 'Narration-bound explanatory view'})
 add('00-brand','brand','branding',120)
 for s in t['scenes']:
  sid=s['id'];n=s['frames'];starts=[round(x*60)-s['startFrame']for x in s['sentenceStarts']];units=[round(x*60)-s['startFrame']for x in s['unitStarts']]
  def at(i):return max(0,min(n,starts[i]))
  def shot(tag,kind,name,a,b,offset=0,reason=None):add(sid+'-'+tag,kind,name,b-a,offset,reason)
  if sid=='R01':shot('wait','game','game-loading',0,n)
  elif sid=='R02':
   k=min(at(2),480);shot('scene','native','overview',0,k);shot('relation','diagram','pipeline',k,n)
  elif sid=='R03':
   a=at(1);b=at(3);shot('surface','native','surface',0,a);shot('points','native','vertices',a,b);shot('screen','diagram','projection',b,n)
  elif sid=='R04':shot('projection','diagram','projection',0,n)
  elif sid=='R05':
   k=at(1);shot('surface','native','surface',0,k);shot('skin','native','skinning',k,n)
  elif sid=='R06':
   k=at(1);shot('weights','native','weights',0,k);shot('data','graphic','weight-data',k,n)
  elif sid=='R07':
   a=at(2);b=min(n,a+480);shot('points','native','vertices',0,a);shot('mesh','native','mesh',a,b)
   if b<n:shot('mesh-read','unity-still','mesh',b,n,reason='The same triangle topology remains visible while defining mesh; no movement is implied')
  elif sid=='R08':shot('coverage','diagram','coverage',0,n)
  elif sid=='R09':
   k=at(2);a=min(k,480);shot('solid','native','solid',0,a)
   if a<k:shot('shader','diagram','pipeline',a,k)
   shot('texture','native','surface',k,n)
  elif sid=='R10':shot('coordinates','graphic','uv-data',0,n)
  elif sid=='R11':
   k=at(4);shot('interpolate','diagram','interpolation',0,k);shot('sample','native','surface',k,n)
  elif sid=='R12':
   k=min(n,720);shot('light','native','normal',0,k)
   if k<n:shot('relation','unity-still','normal',k,n,reason='Read the actual outward normal and surface direction after the moving light comparison')
  elif sid=='R13':
   a=at(1);b=units[2];shot('pixel','native','surface',0,a);shot('interior','native','interior',a,b);shot('dissolve','native','effects',b,n,1)
  elif sid=='R14':
   a=at(1);b=min(n,a+480);shot('before','native','overview',0,a);shot('bad-depth','native','occlusion',a,b)
   if b<n:shot('read-result','unity-still','occlusion',b,n,reason='Read the visibly incorrect occlusion while explaining the disabled depth test')
  elif sid=='R15':shot('painter','diagram','painter',0,n)
  elif sid=='R16':
   k=at(2);shot('compare','diagram','depth_cell',0,k);shot('depth','unity-still','postprocess-linear-depth',k,n)
  elif sid=='R17':shot('same-cell','diagram','depth_cell',0,n)
  elif sid=='R18':shot('early-test','diagram','earlyz',0,n)
  elif sid=='R19':
   a=min(at(1),480);b=min(at(3),a+480);shot('far','native','order_far',0,a);shot('near','native','order_near',a,b);shot('work','diagram','ordering',b,n)
  elif sid=='R20':
   k=at(3);shot('compute','diagram','compute',0,k);shot('water','native','water_render',k,n)
  elif sid=='R21':
   a=at(1);b=at(2);shot('height','diagram','height_grid',0,a);shot('impulse','native','water_render',a,b);shot('read','diagram','wave_update',b,n)
  elif sid=='R22':shot('step','diagram','wave_update',0,n)
  elif sid=='R23':
   k=max(at(2),n-480);shot('handoff','diagram','handoff',0,k);shot('result','native','water_render',k,n,0)
  elif sid=='R24':
   k=min(at(1),480);shot('scene','native','overview',0,k);shot('image-input','graphic','post-handoff',k,n)
  elif sid=='R25':shot('bloom','graphic','bloom-stages',0,n)
  elif sid=='R26':shot('depth-reused','graphic','depth-reuse',0,n)
  elif sid=='R27':
   k=at(2);shot('roles','diagram','recap',0,k);shot('question','game','game-loading',k,n,13)
  elif sid=='R28':shot('hardware','graphic','hardware',0,n)
  elif sid=='R29':
   k=at(3);shot('compile','diagram','compile',0,k);shot('pso','graphic','pso',k,n)
  elif sid=='R30':shot('stutter','diagram','stutter',0,n)
  elif sid=='R31':
   k=min(at(1),480);shot('prepare','game','game-loading',0,k,30);shot('before-use','diagram','stutter',k,n)
  elif sid=='R32':shot('cache','diagram','cache',0,n)
  elif sid=='R33':
   k=max(at(3),n-480);shot('recap','diagram','recap',0,k);shot('answer','native','overview',k,n)
 add('99-membership','brand','membership',600)
 cursor=0
 for cut in cuts:cut['startFrame']=cursor;cursor+=cut['frames'];cut['endFrame']=cursor
 assert cursor==t['totalFrames'];save(E/'cut-ledger.json',cuts)
 errors=[]
 for q in cuts:
  if q['kind']in['native','game','brand']:
   v=next(z for z in probe(Path(q['source']))['streams']if z['codec_type']=='video');available=float(v.get('duration',0))-q['sourceIn']
   if q['frames']/60>available+1/60:errors.append((q['key'],q['frames']/60,available))
 if errors:raise RuntimeError('Actual shot duration exceeded; adjust semantic cut boundaries, never loop or slow clips: '+str(errors))
 if plan_only:print('Cut ledger valid:',len(cuts),'shots');return
 out=E/'segments';out.mkdir(exist_ok=True)
 for q in cuts:
  dest=out/(q['key']+'.mp4');receipt=dest.with_suffix('.json');spec={**q,'sourceSha256':sha(Path(q['source']))}
  if dest.exists()and receipt.exists()and read(receipt)==spec:continue
  still=q['kind']in['graphic','unity-still'];inputs=['-loop','1','-framerate','60','-i',q['source']]if still else['-ss',q['sourceIn'],'-threads','2','-i',q['source']]
  vf='fps=60,setsar=1'
  if q['kind']=='diagram':vf+=',tpad=stop_mode=clone:stop_duration=60' # The completed relation remains readable during its explanation.
  if q['kind']=='unity-still':
   textpath=E/(q['key']+'-title.txt');label={'postprocess-linear-depth':'Depth Buffer (깊이 버퍼) · 같은 카메라의 실제 깊이','mesh':'Mesh (메시) · 정점 세 개가 삼각형 표면으로','normal':'Normal (법선) · 표면 방향과 광원 방향','occlusion':'깊이 검사 꺼짐 · 벽 뒤의 다리가 앞에 표시됨'}[Path(q['source']).stem];textpath.write_text(label,encoding='utf8');vf+=f",drawbox=x=0:y=0:w=1920:h=160:color=black:t=fill,drawtext=fontfile='{FONT}':textfile='{textpath.name}':x=96:y=48:fontsize=48:fontcolor=0xe8cf83"
  ff([*inputs,'-vf',vf,'-frames:v',q['frames'],'-an',*enc(),dest],'cut-'+q['key']);save(receipt,spec);print('CUT',q['key'],q['frames'],flush=True)
 concat=E/'segments.concat.txt';concat.write_text(''.join("file '"+(out/(q['key']+'.mp4')).as_posix()+"'\n"for q in cuts),encoding='utf8')
 ff(['-f','concat','-safe','0','-i',concat,'-c','copy','-an',E/'visuals.mp4'],'concat');print('Visual sequence ready',flush=True)

def assemble():
 t=read(E/'timing.json');target=t['seconds'];D=W/'delivery';D.mkdir(exist_ok=True)
 ff(['-i',V/'narration.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json','-f','null','-'],'measure-voice');txt=(E/'measure-voice.log').read_text('utf8');m=json.loads(txt[txt.rfind('{'):txt.rfind('}')+1]);save(E/'loudness-input.json',m)
 af=f"loudnorm=I=-16:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,adelay=2000:all=1,asetpts=N/SR/TB,apad,atrim=duration={target}"
 ff(['-i',V/'narration.wav','-af',af,'-ar','48000','-ac','2','-c:a','pcm_f32le',E/'voice-aligned.wav'],'voice-aligned')
 source=W/'tlou-source-audio.wav';assert source.exists(),'Preserve the selected game source sound; never assume a video-only download was silent.'
 inspection=read(P/'research/source-audio-inspection.json');assert inspection['sha256']==sha(source)
 sm=inspection['levels'];source_af=f"loudnorm=I=-23:TP=-2:LRA=11:measured_I={sm['input_i']}:measured_TP={sm['input_tp']}:measured_LRA={sm['input_lra']}:measured_thresh={sm['input_thresh']}:offset={sm['target_offset']}:linear=true,aresample=48000,asetpts=N/SR/TB"
 ff(['-i',source,'-af',source_af,'-ar','48000','-ac','2','-c:a','pcm_f32le',E/'source-game-normalized.wav'],'source-game-normalized')
 voice,sr=sf.read(E/'voice-aligned.wav',dtype='float32',always_2d=True);game,gr=sf.read(E/'source-game-normalized.wav',dtype='float32',always_2d=True);assert sr==gr==48000
 mix=np.zeros_like(voice);used=[]
 for cut in read(E/'cut-ledger.json'):
  if cut['kind']!='game':continue
  start=round(cut['startFrame']/60*sr);count=round(cut['frames']/60*sr);origin=round(cut['sourceIn']*sr);clip=game[origin:origin+count].copy();assert len(clip)==count
  fade=min(round(.08*sr),count//2);clip[:fade]*=np.linspace(0,1,fade)[:,None];clip[-fade:]*=np.linspace(1,0,fade)[:,None];mix[start:start+count]+=clip
  used.append({'cut':cut['key'],'timelineStart':start/sr,'duration':count/sr,'originalSourceStart':20+origin/sr,'sourceSha256':sha(source)})
 # Offline, sample-indexed ducking keeps every source frame aligned and avoids timestamp drift.
 block=480;pad=(-len(voice))%block;vpad=np.pad(voice,((0,pad),(0,0)));energy=np.sqrt(np.mean(vpad.reshape(-1,block,2)**2,axis=(1,2)));targets=np.where(energy>10**(-45/20),10**(-10/20),1.0);gain=1.;envelope=[]
 for value in targets:
  coefficient=np.exp(-.01/(.03 if value<gain else .25));gain=float(value+(gain-value)*coefficient);envelope.append(gain)
 gains=np.interp(np.arange(len(voice)),np.arange(len(envelope))*block,np.asarray(envelope));mix*=gains[:,None];result=voice+mix;peak=float(np.max(np.abs(result)));safety=min(1.,10**(-1.0/20)/max(peak,1e-12));result*=safety
 sf.write(E/'final-mix.wav',result,sr,subtype='PCM_24');save(E/'source-audio-ledger.json',{'addedBGM':False,'gameSourceTargetLUFS':-23,'speechDuckingDb':-10,'attackSeconds':.03,'releaseSeconds':.25,'alignedBySampleIndex':True,'masterSafetyGain':safety,'cuts':used,'sourceInspection':'research/source-audio-inspection.json'})
 clean=D/'shader-journey.clean.mp4';captioned=D/'shader-journey.captioned.mp4'
 ff(['-i',E/'visuals.mp4','-i',E/'final-mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',target,clean],'mux-clean')
 ff(['-threads','2','-i',clean,'-vf',"ass=filename='captions.ko.ass'",'-frames:v',t['totalFrames'],*enc(),'-c:a','copy','-movflags','+faststart',captioned],'burn-captions')
 for lang in ['ko','en']:(D/f'shader-journey.{lang}.srt').write_bytes((E/f'captions.{lang}.srt').read_bytes())
 save(D/'delivery.json',{'title':'게임은 설치했는데, 셰이더는 왜 내 PC에서 또 만들까?','duration':target,'frames':t['totalFrames'],'width':1920,'height':1080,'fps':60,'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in [clean,captioned,D/'shader-journey.ko.srt',D/'shader-journey.en.srt']],'completeFinalQA':False,'userApproved':False,'youtubeUploaded':False})
 print('Four delivery files ready for final QA',target,flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['prepare','timing','plan','visuals','assemble']);a=ap.parse_args()
 {'prepare':native_prepare,'timing':timing,'plan':lambda:visuals(True),'visuals':visuals,'assemble':assemble}[a.action]()
