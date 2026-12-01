"""Selected-video finishing: native footage, continuous music, current captions.

CPU encodes leave the GPU voice job and other applications untouched.
Existing outputs are reused only when their complete input receipt matches.
"""
from pathlib import Path
import argparse,hashlib,json,math,subprocess
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';L=P/'production/local';E=L/'edit';Q=L/'qa'
for p in [E,Q]:p.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def ff(args,log=None):
 result=subprocess.run(['ffmpeg','-hide_banner','-nostdin',*map(str,args)],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 text=result.stderr.decode('utf-8','replace')
 if log:log.write_text(text,encoding='utf-8')
 if result.returncode:raise RuntimeError(text[-6000:])
 return text
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def measured(p):
 log=ff(['-nostats','-i',p,'-af','loudnorm=print_format=json','-f','null','-']);a=log.rfind('{');return json.loads(log[a:log.find('}',a)+1])
def existing(output,inputs):
 receipt=output.with_suffix(output.suffix+'.json')
 if output.exists():
  assert receipt.exists() and read(receipt)['inputs']==inputs,('Changed input; preserve old result',output)
  assert read(receipt)['sha256']==sha(output),('Output changed',output)
  return True
 return False
def record(output,inputs,**extra):save(output.with_suffix(output.suffix+'.json'),{'inputs':inputs,'sha256':sha(output),**extra})
def enc():return ['-c:v','libx264','-preset','fast','-crf','18','-threads','6','-pix_fmt','yuv420p','-r','60','-video_track_timescale','15360','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart']
A=R/'production/batches/animation-18-20261031/contrast-v5/footage/local'
M=R/'projects/animation-assigning/production/local/grid-v1/edit'
SOURCES={'fish':L/'assets/fish.mp4','cafe':L/'assets/cafe.mp4','acnh':A/'acnh-catch-expression.mp4'}
CLIPS=[('01','fish',0,19.5,'Way Too Many Fish!'),('05','cafe',11.4,12.5,'Desktop Cat Cafe'),('06','acnh',0,19,'모여봐요 동물의 숲'),('07','fish',21,21,'Way Too Many Fish!')]

def cuts():
 for ident,key,start,duration,label in CLIPS:
  out=E/f'game-{ident}.mp4';source=SOURCES[key]
  title=E/f'game-{ident}-title.txt';title.write_text(label,encoding='utf-8')
  filt='setpts=PTS-STARTPTS,fps=60,scale=1568:882:flags=lanczos,setsar=1,pad=1920:1080:176:10:color=0x080e0b'
  filt+=",drawtext=fontfile='C\\:/Windows/Fonts/malgun.ttf':textfile='"+title.relative_to(R).as_posix()+"':x=196:y=28:fontsize=29:fontcolor=white:box=1:boxcolor=0x080e0b@0.82:boxborderw=10"
  if key=='acnh':
   # The camera is fixed before the pull. The box identifies bobber + fish;
   # it disappears before the catch moves outside this region.
   filt+=",drawbox=x=748:y=424:w=229:h=176:color=0xf08b7e:t=6:enable='between(t,2.0,7.5)'"
  inp={'source':sha(source),'range':[start,duration],'filter':filt,'encode':enc(),'audio':'source handled separately; trailer music excluded'}
  if existing(out,inp):continue
  assert probe(source)['streams'][0]['width']>=1920
  ff(['-v','error','-ss',start,'-i',source,'-t',duration,'-vf',filt,*enc(),'-an',out],Q/f'cut-{ident}.log')
  record(out,inp,probe=probe(out));print('Game cut',ident,flush=True)
 for name,frames in [('branding',120),('membership',600)]:
  source=M/(name+'.mp4');out=E/(name+'.mp4');inp={'source':sha(source),'frames':frames,'encode':enc()}
  if existing(out,inp):continue
  ff(['-v','error','-i',source,'-vf','fps=60,setsar=1','-frames:v',frames,*enc(),'-an',out],Q/f'{name}.log');record(out,inp)

def audio():
 m=read(P/'project.json');voice=R/m['paths']['narration'];bgm=R/m['audio']['backgroundMusic']['file'];alignment=read(Q/'game-audio-alignment.json');game=R/alignment['combinedSource'];audio_offset=alignment['audioOffsetSeconds']
 assert sha(game)==alignment['combinedSourceSha256'] and sha(SOURCES['acnh'])==alignment['existingVideoSha256']
 jobs=read(L/'visual-jobs.json');assert jobs['measured'];total=12+jobs['totalFrames']/60
 start=2+next(j['startFrame']/60 for j in jobs['jobs'] if j['id']=='06');game_dur=19
 out=E/'final-mix.m4a';inp={'voice':sha(voice),'bgm':sha(bgm),'game':sha(game),'total':total,'gameStart':start,'script':sha(Path(__file__))}
 if existing(out,inp):return
 levels={k:measured(p) for k,p in [('voice',voice),('bgm',bgm),('game',game)]}
 gains={k:target-float(levels[k]['input_i']) for k,target in [('voice',-16),('bgm',-28),('game',-23)]}
 # One constant gain for the narration, not a dynamic compressor.
 stem=E/'narration-stem.wav'
 voice_filter=f"aresample=48000,aformat=channel_layouts=stereo,volume={gains['voice']}dB,adelay=2000:all=1,apad=whole_dur={total},atrim=0:{total}"
 stem_inputs={'voice':sha(voice),'filter':voice_filter}
 if not existing(stem,stem_inputs):
  ff(['-v','error','-i',voice,'-af',voice_filter,'-c:a','pcm_f32le',stem],Q/'voice-stem.log');record(stem,stem_inputs)
 dur=float(probe(bgm)['format']['duration']);copies=max(1,math.ceil((total-1)/(dur-1)))
 filters=[];source='[1:a]aresample=48000,aformat=channel_layouts=stereo'
 if copies>1:
  parts=[f'[copy{i}]' for i in range(copies)];filters.append(source+f',asplit={copies}'+''.join(parts));last=parts[0]
  for i in range(1,copies):
   output=f'[loop{i}]';filters.append(last+parts[i]+f'acrossfade=d=1:c1=tri:c2=tri{output}');last=output
  source=last+'anull'
 filters.append(source+f",atrim=0:{total},asetpts=PTS-STARTPTS,volume={gains['bgm']}dB,afade=t=in:d=0.45,afade=t=out:st={total-.45}:d=0.45[bgm]")
 filters.append(f"[2:a]atrim={audio_offset}:{audio_offset+game_dur},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={gains['game']}dB,afade=t=in:d=0.08,afade=t=out:st={game_dur-.2}:d=0.2,adelay={round(start*1000)}:all=1,apad=whole_dur={total}[game]")
 filters+=['[bgm][game]amix=inputs=2:normalize=0[bed]','[0:a]asplit=2[narration][key]',
           '[bed][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[ducked]',
           f'[narration][ducked]amix=inputs=2:normalize=0,atrim=0:{total},alimiter=limit=0.77:level=false:latency=true[mix]']
 ffile=E/'mix-filter.txt';ffile.write_text(';\n'.join(filters),encoding='utf-8')
 wav=E/'final-mix.wav'
 ff(['-v','error','-i',stem,'-i',bgm,'-i',game,'-filter_complex',';'.join(filters),'-map','[mix]','-ar','48000','-c:a','pcm_f32le',wav],Q/'mix.log')
 ff(['-v','error','-i',wav,'-c:a','aac','-b:a','192k','-ar','48000','-ac','2',out],Q/'mix-encode.log')
 final=measured(out);assert float(final['input_tp'])<=-1.5,final
 report={'inputs':inp,'sourceLevels':levels,'constantGainsDb':gains,'final':final,'filters':filters,'gameWindow':[start,start+game_dur],'bgmCopies':copies,'bgmCrossfadeSeconds':1,'humanListening':False,'gameSync':alignment}
 save(Q/'audio-report.json',report);record(out,inp,measurement=final)
 print('Mix ready',total,'seconds',final,flush=True)

def video():
 m=read(P/'project.json');jobs=read(L/'visual-jobs.json');assert jobs['measured']
 parts=[E/'branding.mp4'];timeline=[{'kind':'brand','start':0,'end':2}];cursor=2
 for j in jobs['jobs']:
  if j['moving']:
   file=E/f"game-{j['id']}.mp4";parts.append(file);duration=j['moving'][2];timeline.append({'kind':'actual-game-motion','scene':j['id'],'start':cursor,'end':cursor+duration,'source':j['moving']});cursor+=duration
  duration=j['frames']/60;parts.append(L/'graphics'/f"{j['name']}.mp4");timeline.append({'kind':'authored-diagram-and-still-analysis','scene':j['id'],'start':cursor,'end':cursor+duration});cursor+=duration
 parts.append(E/'membership.mp4');timeline.append({'kind':'membership-original','start':cursor,'end':cursor+10});cursor+=10
 assert abs(cursor-(jobs['totalFrames']/60+12))<.0001
 for p in parts:assert p.is_file(),p
 listing=E/'final-concat.txt';listing.write_text('\n'.join("file '"+p.as_posix()+"'" for p in parts)+'\n',encoding='utf-8')
 clean=E/'ai-clones-real-risk.clean.mp4';mix=E/'final-mix.m4a';sub=E/'captions.ko.ass';totalframes=jobs['totalFrames']+720
 inp={'segments':[{'path':p.relative_to(R).as_posix(),'sha256':sha(p)} for p in parts],'mix':sha(mix),'frames':totalframes,'encode':enc()}
 if not existing(clean,inp):
  ff(['-v','warning','-f','concat','-safe','0','-i',listing,'-i',mix,'-map','0:v:0','-map','1:a:0','-vf','fps=60,setsar=1','-frames:v',totalframes,*enc(),'-c:a','copy',clean],Q/'clean-render.log');record(clean,inp)
 captioned=E/'ai-clones-real-risk.captioned.mp4';inp={'clean':sha(clean),'ass':sha(sub),'encode':enc()}
 if not existing(captioned,inp):
  ff(['-v','warning','-i',clean,'-vf',"ass='"+sub.relative_to(R).as_posix()+"'",*enc(),'-c:a','copy',captioned],Q/'captioned-render.log');record(captioned,inp)
 save(E/'final-timeline.json',{'frames':totalframes,'duration':cursor,'segments':timeline,'actualMovingSeconds':sum(x['end']-x['start'] for x in timeline if x['kind']=='actual-game-motion'),'ratioPolicy':'reality-check-no-ratio-v1'})
 m['paths'].update(videoClean=clean.relative_to(R).as_posix(),videoBurnedCaptions=captioned.relative_to(R).as_posix())
 m['delivery']['localStorageRoot']='projects/ai-clones-real-risk/production/local/delivery'
 m['membershipOutro']['appliedToFinal']=True;m['status']='final-qa';m['publishReady']=False
 m['finalRender']={'width':1920,'height':1080,'fps':60,'duration':cursor,'openItems':['최종 사용자 청취·발음 검수 대기.'],'knownIssues':[]}
 save(P/'project.json',m);print('Video pair ready',cursor,flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['cuts','audio','video']);args=parser.parse_args()
 assert read(R/'shared/publishing/video-production-control.json')['aiClonesRealRisk20261201']['videoProductionAuthorized']
 {'cuts':cuts,'audio':audio,'video':video}[args.stage]()
