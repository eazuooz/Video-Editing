"""Measured narration, native demo captures, bilingual captions and review delivery."""
from pathlib import Path
import argparse,json,math,hashlib,subprocess,sys,os
import numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];R=P.parents[1];H=P/'production';L=H/'local/report-v1';M=Path('D:/YamyamProduction/gemini-live2d-wave/report-v1');C=M/'captures';E=L/'edit';E.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(R/'projects/animation-breaking-down-attack-animations/production/grid-v1'))
import caption_pipeline as cp
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ff(args,name):
 with (E/(name+'.log')).open('wb')as f:r=subprocess.run(['ffmpeg','-y','-hide_banner','-nostdin',*map(str,args)],cwd=R,stdout=f,stderr=f)
 if r.returncode:raise RuntimeError((E/(name+'.log')).read_text('utf8',errors='replace')[-2800:])
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def measure(p,key):
 ff(['-i',p,'-af','loudnorm=print_format=json','-f','null','-'],'measure-'+key);t=(E/('measure-'+key+'.log')).read_text('utf8');return json.loads(t[t.rfind('{'):t.rfind('}')+1])
def enc():return ['-c:v','h264_nvenc','-preset','p5','-cq','18','-b:v','0','-g','120','-bf','0','-r','60','-pix_fmt','yuv420p','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
groups=[[line.split(' | ')for line in b.splitlines()]for b in (H/'passages.txt').read_text('utf8').strip().split('\n\n')]
caption_splits={
 ('06',0):[
  {'ko':'비슷한 실험도 세 가지 더 찾았습니다.','en':'We found three more related experiments.'},
  {'ko':'첫 번째 게시물은 로컬에서 만든 일러스트를 나노 바나나 3로 나누고,','en':'The first separates a locally generated illustration with Nano Banana 3'},
  {'ko':'안티그래비티로 아바타를 조립한 사례입니다.','en':'and assembles the avatar with Antigravity.'}],
 ('08',0):[
  {'ko':'세 번째 추가 사례는 개인 웹사이트의 안내 캐릭터입니다.','en':'The third additional example is a website guide.'},
  {'ko':'블로그 카드에 커서를 올리면 그 페이지를 소개하고,','en':'Hovering over the blog card changes its introduction,'},
  {'ko':'다른 카드로 옮기면 안내도 바뀝니다.','en':'and moving to another card changes the guidance.'}],
 ('09',1):[
  {'ko':'그다음에는 고개를 양쪽으로 돌리고, 눈을 감고, 입을 열어 보세요.','en':'Then turn the head both ways, close the eyes and open the mouth.'},
  {'ko':'평소에는 가려졌던 경계가 드러나는 순간이 품질을 가릅니다.','en':'Quality becomes clear when previously hidden boundaries are exposed.'}]
}
caption_boundaries={
 ('01',0):('돌리고,','head'),('01',1):('아니라,','video;'),('01',2):('얌얌코딩입니다.','Coding.'),('01',3):('달라졌는지,','demos'),
 ('02',1):('분리하고,','layers'),('02',2):('비어 있다면,','underneath,'),('02',3):('그림과 함께,','artwork'),('02',4):('돕고,','assets;'),
 ('03',0):('시연입니다.','demo.'),('03',1):('만들고,','segmentation,'),('03',2):('있는지,','placement;'),('03',4):('개수보다,','count'),
 ('04',0):('보겠습니다.','controls.'),('04',2):('캐릭터를','own format'),('04',3):('보세요.','delay.'),('04',4):('대신,','artwork,'),
 ('05',0):('스튜디오입니다.','Studio.'),('05',2):('47개 부품과,','parts,'),('05',3):('두면,','possible'),('05',4):('조작입니다.','buttons.'),
 ('06',1):('나뉩니다.','distinct:'),('06',2):('뷰어에서는,','example'),
 ('07',0):('보겠습니다.','character.'),('07',1):('움직이면,','mesh'),('07',2):('보세요.','it.'),('07',4):('있고,','WebGL'),
 ('08',1):('이어서','assembly'),('08',2):('넘어,','display,'),
 ('09',0):('좋습니다.','run.'),('09',2):('가서,','layers,'),('09',3):('반복하면,','use,'),
 ('10',1):('한 장이,','illustration')
}
def authored_units(sid,j,ko,en):
 if (sid,j)in caption_splits:
  units=caption_splits[(sid,j)]
  if (sid,j)==('09',1):
   for u in units:u['twoLineReason']='가려졌던 경계가 드러날 때 품질을 판단한다는 조건과 결론 유지'
  return units
 if (sid,j)in caption_boundaries:
  a,b=caption_boundaries[(sid,j)];ka=ko.index(a)+len(a);eb=en.index(b)+len(b)
  units=[{'ko':ko[:ka].strip(),'en':en[:eb].strip()},{'ko':ko[ka:].strip(),'en':en[eb:].strip()}]
 else:units=[{'ko':ko,'en':en}]
 # Reviewed cohesive clauses; preserve the full predicate when a translated clause needs two lines.
 reasons={('01',2):'그림 한 장을 움직이는 캐릭터로 만드는 실험이라는 중심 주어 유지',('04',4):'표정과 반응을 수정할 수 있다는 결과의 조건을 붙여 유지',('05',4):'얼굴 추적의 별도 웹캠·아이폰 입력 조건을 메뉴와 함께 유지',('07',4):'Cubism 모델 파일과의 비호환 선언을 제품명과 함께 유지',('08',1):'캐릭터 생성→Flow 추출→웹 조립의 세 단계 목록 유지',('03',3):'제작자 보고의 동일 그림·33개→60개 조건을 수치와 함께 유지',('04',1):'움직임 규칙 연결이라는 정의와 리깅 용어를 한 번에 읽게 유지',('07',3):'클릭 후 감쇠하는 관찰 결과와 스프링 물리 원인을 한 절에 유지',('03',1):'깊이·법선·부품 구분이라는 안내 이미지 목록의 단일 목적 유지',('03',4):'독립적으로 움직이는 눈·머리카락 예시와 분리 기준을 한 절에 유지',('06',1):'이미지 모델의 소재 제작과 코딩 도구의 연결 역할을 동일 절에서 대비',('08',3):'게임 적용 제안의 퀘스트·대화창 예시와 시제품 목적을 함께 유지',('09',3):'권한이 있는 그림이라는 조건 뒤 캐릭터 시제품 개선의 결과를 유지'}
 for u in units:
  if (sid,j) in reasons:u['twoLineReason']=reasons[(sid,j)]
 return units
def timing():
 raw=read(L/'voice/narration.timing.json');scripts=read(H/'narration.ko.json')['scenes'];cues=[];scenes=[];reviews=[]
 aliases={'나노바나나3':'나노바나나쓰리','나노바나나삼':'나노바나나쓰리','33개':'서른세개','60개':'예순개','47개':'마흔일곱개','라이브2d':'라이브투디','라이브2디':'라이브투디','웹gpu':'웹지피유','webgpu':'웹지피유','웹gl':'웹지엘','webgl':'웹지엘','cubism':'큐비즘','리깅':'리깅'}
 font=cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500);bold=cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
 for s,g in zip(scripts,groups):
  sid=s['id'];entries=[e for e in raw['entries']if e['scene_id']==sid];start=2+entries[0]['start'];wav=L/'voice/chunks'/f'{sid}-scene.wav';dur=sf.info(wav).duration;q=read(L/'voice/asr'/f'{sid}.json');assert sha(wav)==q['audio_sha256']
  words=[];last=0
  for w in q['words']:
   a,b=w['timestamp'];a=max(last,a or 0);b=min(dur,b if b is not None else dur)
   if b>a+.0001:words.append({'text':w['text'],'timestamp':[a,b]});last=b
  alltext=' '.join(x[0]for x in g);beg,end,quality=cp.align_characters(alltext,words,dur,aliases,.93);offset=0
  for j,(ko,en)in enumerate(g):
   count=len(cp.normalized(ko,aliases));a=start+beg[offset];b=start+end[offset+count-1];offset+=count
   try:parts=cp.partition_pair(ko,en,font,authored_units(sid,j,ko,en))
   except ValueError as ex:raise ValueError((sid,j,str(ex)))from ex
   # Partitioning keeps complete sentence text; exact words set every boundary.
   position=offset-count
   for unit in parts:
    n=len(cp.normalized(unit['ko'],aliases));aa=start+beg[position];bb=start+end[position+n-1];position+=n
    row={'cue':len(cues)+1,'scene':sid,'sentence':j,'start':round(aa,2),'end':round(bb,2),'ko':unit['ko'],'en':unit['en'],'emphasis':{'ko':None,'en':None}}
    for lang in ['ko','en']:
     wrapped=cp.wrap(row[lang],font);assert wrapped,(sid,j,lang,row[lang]);row[lang]='\n'.join(wrapped);cp.geometry(row[lang],font,bold)
    cues.append(row)
  scenes.append({'id':sid,'title':s['title'],'startFrame':round(start*60),'audioSeconds':dur,'start':start,'end':start+dur,'sentences':[min(c['start']for c in cues if c['scene']==sid and c['sentence']==j)for j in range(len(g))]})
  reviews.append({'scene':sid,'voiceSha256':sha(wav),**quality})
 total=math.ceil((2+raw['duration_seconds'])*60)+600
 for i,s in enumerate(scenes):s['endFrame']=scenes[i+1]['startFrame']if i+1<len(scenes)else total-600;s['frames']=s['endFrame']-s['startFrame']
 for i,c in enumerate(cues):assert c['end']>c['start']and(i==0 or c['start']>=cues[i-1]['end']-.001),(i,c)
 for lang in ['ko','en']:
  (E/f'captions.{lang}.srt').write_text(''.join(f"{c['cue']}\n{cp.srt_stamp(c['start'])} --> {cp.srt_stamp(c['end'])}\n{c[lang]}\n\n"for c in cues),encoding='utf8')
  (E/f'captions.{lang}.ass').write_text(cp.ass_header('Malgun Gothic')+''.join(cp.ass_events(c,cp.geometry(c[lang],font,bold),lang)for c in cues),encoding='utf8')
 save(E/'cues.json',cues);save(E/'timing.json',{'scenes':scenes,'totalFrames':total,'seconds':total/60,'captionAlignment':reviews,'allTextRetained':True});print('Timing',total/60,len(cues),flush=True)

def font(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf'if bold else'malgun.ttf'),size)
def graphics():
 """Editorial diagrams use actual captured stills and concise Korean explanation."""
 W,H=1920,1080
 def base(title):
  im=Image.new('RGB',(W,H),'#0b100d');d=ImageDraw.Draw(im);d.text((76,52),title,font=font(58,True),fill='#f7d884');d.line((76,142,1840,142),fill='#506056',width=2);return im,d
 im,d=base('Nano Banana 3  /  그림을 움직일 재료로')
 shot=Image.open(C/'google-layers.png').convert('RGB');shot.thumbnail((1120,630));im.paste(shot,(76,185))
 for y,n,a,b in[(215,'01','분리','눈 · 입 · 머리카락'),(425,'02','보완','가려진 부분을 채우기'),(635,'03','제어','각 부분에 움직임 연결')]:
  d.text((1260,y),n,font=font(38,True),fill='#79d2bf');d.text((1340,y-10),a,font=font(52,True),fill='white');d.text((1260,y+75),b,font=font(34),fill='#d7dfd8')
 im.save(E/'layers-card.png')
 im,d=base('이미지 모델 + 코딩 도구')
 shot=Image.open(C/'denier-post.png').convert('RGB');crop=shot.crop((660,58,1260,240));im.paste(crop,(76,200))
 d.text((820,220),'코딩 도구가 만든 동작과',font=font(44,True),fill='white');d.text((820,290),'분리한 그림을 연결',font=font(44,True),fill='white');d.text((820,380),'시연 게시물의 제작 방식 요약',font=font(30),fill='#b6c9bf')
 d.text((76,625),'게시물에 공개된 제작 흐름',font=font(34),fill='#b6c9bf')
 nodes=[(76,'캐릭터 일러스트','로컬에서 준비'),(695,'Nano Banana 3','부품 이미지 분리'),(1314,'Antigravity','아바타 동작 조립')]
 for x,a,b in nodes:
  d.line((x,714,x+520,714),fill='#79d2bf',width=7);d.text((x,748),a,font=font(43,True),fill='white');d.text((x,814),b,font=font(34),fill='#d7dfd8')
 for x in [625,1245]:d.line((x,777,x+40,777),fill='#f7d884',width=7);d.polygon([(x+40,777),(x+25,765),(x+25,789)],fill='#f7d884')
 im.save(E/'roles-card.png')
 im,d=base('캐릭터를 넣을 곳부터 정하기')
 for x,title,rows in[(100,'웹 아바타',['브라우저에서 실행','자체 포맷과 플레이어','커서 · 버튼 · 대화 UI']),(1010,'Cubism 모델',['대상 프로그램 호환 확인','모델 파일 · 파라미터 확인','내보내기 뒤 직접 테스트'])]:
  d.text((x,225),title,font=font(55,True),fill='#79d2bf');
  for j,row in enumerate(rows):d.text((x,350+128*j),row,font=font(42),fill='white')
 d.text((100,790),'같은 모습으로 움직여도, 실행 방식은 다를 수 있습니다.',font=font(41,True),fill='#f7d884');im.save(E/'compat-card.png')
 im,d=base('그림 한 장 → 조작 가능한 캐릭터')
 for x,key,a,b in[(70,'forge-live-1.png','나누기','독립적으로 움직일 부품'),(695,'misaka-live-3.png','연결하기','표정과 입력 반응'),(1320,'kumi-live-3.png','검증하기','경계 · 가림 · 움직임')]:
  shot=Image.open(C/key).convert('RGB');shot=shot.crop((520,110,1360,950)).resize((530,530),Image.Resampling.LANCZOS);im.paste(shot,(x,195));d.text((x,750),a,font=font(50,True),fill='#79d2bf');d.text((x,819),b,font=font(31),fill='white')
 im.save(E/'recap-card.png')
 print('Four editorial stills saved',flush=True)

def visuals():
 t=read(E/'timing.json');segments=[];cutlog=[]
 selected=set(filter(None,os.environ.get('YAMYAM_AVATAR_SEGMENTS','').split(',')));prior={x['key']:x for x in read(E/'cut-ledger.json')}if selected else{}
 branding=R/'projects/animation-assigning/production/local/grid-v1/edit'
 def cut(key,source,at,frames,label=None,still=False,box=None):
  out=E/(key+'.mp4');labelpath=E/(key+'.txt')
  if label:labelpath.write_text(label,encoding='utf8')
  args=['-loop','1','-framerate','60','-i',source]if still else['-ss',max(0,at),'-threads','3','-i',source]
  vf='fps=60,setsar=1'if still or 'branding' in key or 'membership' in key else 'fps=60,scale=1472:828:flags=lanczos,setsar=1,pad=1920:1080:224:50:color=0x0b100d'
  if label:vf+=",drawtext=fontfile='C\\:/Windows/Fonts/malgunbd.ttf':textfile='"+labelpath.relative_to(R).as_posix()+"':x=224:y=3:fontsize=34:fontcolor=0xf7d884"
  if box:
   x,y,w,h=box;vf+=f',drawbox=x={224+x*1472/1920}:y={50+y*828/1080}:w={w*1472/1920}:h={h*828/1080}:color=0xff665c:t=5'
  if selected and key not in selected:
   old=prior[key];assert (old['source'],old['sourceIn'],old['frames'],old['label'],old['box'])==(str(source),at,frames,label,box),(key,'Unselected segment changed')
  else:ff([*args,'-vf',vf,'-frames:v',frames,'-an',*enc(),out],key)
  v=next(s for s in probe(out)['streams']if s['codec_type']=='video');assert int(v['nb_frames'])==frames,(key,v.get('nb_frames'),frames)
  segments.append(out);cutlog.append({'key':key,'source':str(source),'sourceIn':at,'frames':frames,'label':label,'still':still,'box':box})
 cut('00-branding',branding/'branding.mp4',0,120)
 for s in t['scenes']:
  sid=s['id'];n=s['frames'];starts=[round(x*60)-s['startFrame']for x in s['sentences']]
  def at(j):return max(0,starts[j])
  if sid=='01':
   k=at(2);cut('01-a1',C/'misaka-live.webm',0,240,'커서에 반응하는 고개');cut('01-a2',C/'misaka-live.webm',10.8,k-240,'버튼을 누르면 표정 변경');cut('01-b',C/'forge-live.webm',1,n-k,'웹에서 직접 실행한 아바타')
  elif sid=='02':cut('02-layers',E/'layers-card.png',0,n,still=True)
  elif sid=='03':
   k=at(1);z=at(3);cut('03-a',C/'forge-live.webm',0,k,'Live2D Forge · 얼굴과 머리카락의 움직임');cut('03-b',C/'forge-workflow.png',0,z-k,still=True);cut('03-c',C/'forge-live.webm',2,n-z,'60개 레이어 구성 · 제작자 공개 자료')
  elif sid=='04':
   k=at(3);cut('04-a1',C/'forge-live.webm',19.2,480,'눈 · 고개 · 입 모양을 각각 제어');cut('04-a2',C/'forge-live.webm',35.5,k-480,'입 모양 제어 · 리깅과 플레이어');cut('04-b',C/'forge-live.webm',3,n-k,'머리카락이 늦게 따라오는 움직임')
  elif sid=='05':
   k=at(1);z=at(2);v=at(4);cut('05-a',C/'misaka-live.webm',11.8,k,'표정 선택 · 행복 / 윙크',box=[26,125,238,144]);cut('05-b',C/'misaka-live.webm',23.8,z-k,'입 모양 · A / I / U / E / O',box=[24,280,240,65]);cut('05-c',C/'misaka-live.webm',29.3,v-z,'눈과 입을 여러 겹으로 분리');cut('05-d',C/'misaka-live.webm',0,n-v,'커서·버튼 시연 / 얼굴 추적은 별도 입력')
  elif sid=='06':
   k=at(2);cut('06-a',E/'roles-card.png',0,k,still=True);cut('06-b',C/'kumi-live.webm',0,n-k,'공개 뷰어에서 움직임의 구조 살펴보기')
  elif sid=='07':
   k=at(2);z=at(3);cut('07-a',C/'kumi-live.webm',13.3,k,'메시 · 삼각형의 꼭짓점으로 그림 변형');cut('07-b',C/'kumi-live.webm',20.5,z-k,'고개 방향을 바꾸고 원래대로');cut('07-c',C/'kumi-live.webm',38.2,n-z,'클릭 반응 → 스프링 물리 → 흔들림 감소')
  elif sid=='08':cut('08-site',C/'tagamy-live.webm',0,n,'사이트 안내 · 커서 위치에 따라 설명 변경')
  elif sid=='09':
   k=at(1);cut('09-a',E/'compat-card.png',0,k,still=True);cut('09-b',C/'kumi-live.webm',20,n-k,'실사용 전 확인 · 얼굴 각도 / 경계 / 가림')
  else:cut('10-recap',E/'recap-card.png',0,n,still=True)
 cut('99-membership',branding/'membership.mp4',0,600)
 (E/'concat.txt').write_text('\n'.join("file '"+p.as_posix()+"'"for p in segments)+'\n',encoding='utf8');save(E/'cut-ledger.json',cutlog);print('Visuals',len(segments),flush=True)

def audio():
 t=read(E/'timing.json');voice=L/'voice/narration.wav';music=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3';assert sha(music).lower()=='06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'
 levels={k:measure(p,k)for k,p in[('voice',voice),('music',music)]};vg=-16-float(levels['voice']['input_i']);mg=-28-float(levels['music']['input_i']);total=t['seconds']
 vf=f'aresample=48000,aformat=channel_layouts=stereo,volume={vg}dB,adelay=2000:all=1,apad=whole_dur={total},atrim=0:{total}'
 ff(['-i',voice,'-af',vf,'-c:a','pcm_f32le',E/'narration-stem.wav'],'voice-stem')
 filt=f'[0:a]asplit=2[vo][key];[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={mg}dB,atrim=0:{total},afade=t=in:d=0.45,afade=t=out:st={total-.45}:d=0.45[bg];[bg][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[duck];[vo][duck]amix=inputs=2:normalize=0,atrim=0:{total},alimiter=limit=0.79:level=false:latency=true[mix]'
 ff(['-i',E/'narration-stem.wav','-stream_loop','-1','-i',music,'-filter_complex',filt,'-map','[mix]','-c:a','pcm_f32le',E/'final-mix.wav'],'mix');ff(['-i',E/'final-mix.wav','-c:a','aac','-b:a','192k',E/'audio.m4a'],'aac')
 final=measure(E/'audio.m4a','final')
 if float(final['input_tp'])>-1.5:
  correction=-1.8-float(final['input_tp']);ff(['-i',E/'final-mix.wav','-af',f'volume={correction}dB','-c:a','aac','-b:a','192k',E/'audio.m4a'],'aac-truepeak-correction');final=measure(E/'audio.m4a','final-corrected')
 assert float(final['input_tp'])<=-1.5
 save(E/'audio-review.json',{'voice':sha(voice),'music':sha(music),'inputs':levels,'narrationConstantGainDb':vg,'musicConstantGainDb':mg,'final':final,'sourceSound':'Direct browser control captures are silent; no unverified post music, microphone or synthesized source speech included.','humanListening':False,'finalMixAsr':False});print('Audio',final,flush=True)

def render():
 t=read(E/'timing.json');ff(['-f','concat','-safe','0','-i',E/'concat.txt','-i',E/'audio.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',E/'clean.mp4'],'clean')
 ff(['-i',E/'clean.mp4','-vf',"ass='"+(E/'captions.ko.ass').relative_to(R).as_posix()+"'",'-frames:v',t['totalFrames'],*enc(),'-c:a','copy','-movflags','+faststart',E/'captioned.mp4'],'captioned')
 manifest=read(P/'project.json');manifest['paths'].update({k:(E/v).relative_to(R).as_posix()for k,v in{'videoClean':'clean.mp4','videoBurnedCaptions':'captioned.mp4','captionsKo':'captions.ko.srt','captionsEn':'captions.en.srt','timeline':'timing.json','audioMix':'final-mix.wav'}.items()});manifest['paths']['narration']=(L/'voice/narration.wav').relative_to(R).as_posix();manifest['status']='final-qa';save(P/'project.json',manifest)
 print('Encoded video pair',t['seconds'],flush=True)

def qa():
 t=read(E/'timing.json');report={}
 for name in ['clean','captioned']:
  p=E/(name+'.mp4');ff(['-v','error','-i',p,'-f','null','-'],'decode-'+name);q=probe(p);v=next(s for s in q['streams']if s['codec_type']=='video');assert(v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',t['totalFrames']);report[name]={'sha256':sha(p),'frames':v['nb_frames'],'decode':True,'duration':q['format']['duration']}
 save(E/'encoded-verification.json',report);print('Both masters decoded',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('stage',choices=['timing','graphics','visuals','audio','render','qa']);args=a.parse_args();globals()[args.stage]()
