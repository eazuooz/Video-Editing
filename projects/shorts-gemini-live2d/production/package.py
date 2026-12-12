"""Build local-only viewing bundle, source and delivery records for this cut."""
from edition import *
import re,shutil
pub=P/'publishing'
s=P.name
timeline=read(H/'timeline.json')
cp=read(G/'production/checkpoint.json')
ko='그림 한 장이 어떻게 윙크할까? #게임개발 #AI아바타 #버튜버 #Gemini #Live2D'
en='How Does a Drawing Wink? #GameDev #AIAvatar #VTuber #Gemini #Live2D'
chapters=['마우스와 표정 버튼','앞머리 뒤에 숨은 이마','Gemini와 그림 조각','눈과 입을 움직이는 리깅','삼각형 그물로 얼굴 움직이기','행복과 윙크 비교','윙크를 유지하고 입 모양만 바꾸기']
def materials():
 pub.mkdir(exist_ok=True)
 for k,title in [('ko',ko),('en',en)]:
  assert title.count('#')==5 and len(title)<100
  old=(G/'publishing'/f'description.{k}.txt').read_text('utf-8-sig')
  community=old[old.index('얌얌코딩은' if k=='ko' else 'Yamyam Coding —'):old.index('출처·자료' if k=='ko' else 'Sources, assets')].strip()
  sources='\n'.join(old[old.index(a):old.index(b)].strip() for a,b in [('Google Nano Banana 3','Google Flow'),('pengx17','AiDeNier'),('kumi0708','tagamy')])
  music='Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
  if k=='ko':
   desc=f"""앞머리를 옆으로 밀자 얼굴에 구멍이 났습니다. 원래 안 보이던 이마까지 그려야 그림이 자연스럽게 움직여요.

Gemini의 나노 바나나 3로 그림을 나누고 빈 곳을 채우는 단계부터, 움직임 규칙을 연결하는 리깅과 삼각형 그물인 메시까지 살펴봅니다. 마지막에는 랑코어 스튜디오에서 윙크를 유지한 채 입 모양만 바꿔 봅니다.

전체 시연　{cp['youtubeUrl']}
글과 도구 모음　{cp['wiki']}

{community}

자료와 직접 녹화한 웹 시연
{sources}

시연별 캐릭터와 그림의 권리는 각 제작자와 권리자에게 있습니다. Live2D Forge의 예시에는 Bluepoch의 리버스 1999 캐릭터 베릴에서 영감을 얻은 그림이 쓰였습니다. 각 시연의 조작 장면을 설명 목적으로 발췌했습니다.
제작　얌얌코딩 자체 레이어 도해, 원래 내레이션 음원 발췌(Qwen3-TTS 1.7B), FFmpeg

배경음악　일부 발췌, 음량 조절, 발화 중 감쇠 및 시작과 끝 페이드
{music}"""
  else:
   desc=f"""Move the bangs and a hole appears. The forehead needs to be there even when the hair hides it.

See how Google's Nano Banana 3 separates the artwork and fills the missing areas, how rigging links parts to controls, and how a triangular mesh changes shape. Then watch the mouth switch from A to O while the character holds a wink in LangCore Studio.

Full demonstration　{cp['youtubeUrl']}
Article and tools　{cp['wiki']}

{community}

References and web demos recorded by Yamyam Coding
{sources}

Demo artwork belongs to the respective creators and rightsholders. The Live2D Forge example credits art inspired by Beryl from Reverse: 1999 (Bluepoch). Brief excerpts illustrate the controls being discussed.
Production　Original layer diagrams, excerpts of our own Qwen3-TTS 1.7B narration, FFmpeg

Music　Excerpt with level adjustment, narration ducking and fades
{music}"""
  for field,value in [('title',title),('description',desc)]:
   p=pub/f'{field}.{k}.txt'
   p.write_text(value.strip()+'\n','utf8')
   shutil.copyfile(p,O/p.name)
 html=(H/'review.html').read_text('utf8')
 chapter_list=''.join(f'<li><button data-time="{row["firstFrame"]/60:.6f}"><span>00:{row["firstFrame"]//60:02d}</span>{name}</button></li>' for name,row in zip(chapters,timeline['segments'],strict=True))
 (O/'index.html').write_text(html.replace('%%CHAPTERS%%',chapter_list),'utf8')
def scene_map():
 from film import cuts
 rows=[]
 for i,(a,name,t,crop,header) in enumerate(cuts):
  b=cuts[i+1][0] if i+1<len(cuts) else timeline['frames']
  rows.append(dict(startFrame=a,endFrameExclusive=b,source=(C/(name+'-live.webm')).as_posix() if crop else 'layers.py / '+name,
                  offsetSeconds=t,xySquare=crop,header=header,captionIds=[r['id'] for r in timeline['cues'] if r['start']*60<b and r['end']*60>a]))
 save(H/'footage-cuts.json',dict(fps=60,cuts=rows))
def prep():
 materials()
 scene_map()
 prefix=P.relative_to(R).as_posix()+'/production/'
 paths=dict(script=prefix+'script.json',timeline=prefix+'timeline.json',footageCuts=prefix+'footage-cuts.json',narration=str(A/'narration.wav'),audioMix=str(A/'sound.m4a'),
       videoClean=str(O/f'{s}.clean.mp4'),videoBurnedCaptions=str(O/f'{s}.captioned.mp4'),captionsKo=str(O/f'{s}.ko.srt'),captionsEn=str(O/f'{s}.en.srt'),thumbnail=str(O/'cover.jpg'),review=str(O/'index.html'))
 save(P/'project.json',dict(slug=s,title=ko,status='local-review',format='shorts',revision='v1',paths=paths,
   source=dict(slug=G.name,video=cp['youtubeUrl'],wiki=cp['wiki'],masterSha256=cp['masterSha256']),
   youtubeAuthorized=False,humanReview=False,technical=dict(width=1080,height=1920,fps=60,frames=timeline['frames'])))
 save(H/'worklist-row.json',dict(id='SHORT-GEMINI-LIVE2D',slug=s,title=ko,series='게임 개발 기술 쇼츠',productionStatus='58.23초 1080×1920 60fps 자막본·클린본·한영 자막 제작',reviewStatus='로컬 검수본 준비, 사용자 검수 전',platformStatus='미업로드·미예약',evidence=[prefix+'checkpoint.json',prefix+'review-ledger.json'],reviewUrl=(O/'index.html').as_uri(),wikiUrl=cp['wiki']))
def finalize():
 technical=read(Q/'encoded.json')
 project=read(P/'project.json')
 for k,v in project['paths'].items():assert Path(v).exists(),k
 page=(O/'index.html').read_text('utf8')
 assert page.count('data-time=')==7 and '%%' not in page
 for f in re.findall(r'(?:src|href|poster)="([^"]+)"',page):
  if not f.startswith('https://'):assert (O/f).is_file(),f
 for name,item in technical['verified'].items():assert item['sha256']==sha(O/f'{s}.{name}.mp4')
 asr=read(Q/'readback/short.asr-review.json')
 assert asr['complete'] and len(asr['scenes'])==2
 assert sha(L/'voice/narration.wav')==timeline['sourceVoice'] and sha(M)==timeline['sourceBgm']
 capture=read(C/'capture-ledger.json')
 assets=[dict(source=r['key'],sha256=sha(Path(r['file'])),url=r['url'],events=r['events']) for r in capture if r['key'] in ('misaka-live','forge-live','kumi-live')]
 assert len(assets)==3
 items={f.name:dict(sha256=sha(f),bytes=f.stat().st_size) for f in O.iterdir() if f.is_file() and f.name!='review.json'}
 ledger=dict(version='v1',source=project['source'],assets=assets,filenames=items,folder=str(O),
  checks=technical,sourcePtsSha256=sha(Q/'decoded-source-pts.json'),externalReview=str(Q),
  voice=dict(originalSegments=timeline['segments'],asr=[{k:r[k] for k in ('similarity','differences')} for r in asr['scenes']],
             asrFileSha256=sha(Q/'readback/short.asr-review.json'),wordReview='At 30.83s the existing spoken line sounds like 불리한 그림에. Preserve the original read and the spelling 분리한 그림에. Both ASR runs substituted five characters, no omissions.'),
  layout=dict(panel=[48,396,984,984],captionCenter=540,headlineCenter=540,phoneWidth=375,coverCrops=['9:16','4:5','1:1']),
  selection='Preserve the published voice between original sentence pauses. Recompose the original uncaptioned recordings for vertical viewing and explain the occluded forehead with independently drawn layers. Keep the existing full lesson wiki for this recut.',
  temp=str(Path(tempfile.gettempdir())),cache=str(B/'cache'),humanReview=False,uploaded=False,postUploadPlayback=None,postUploadThumbnail=None)
 ledger.update(read(Q/'inspection.json'))
 save(H/'review-ledger.json',ledger)
 save(O/'review.json',ledger)
 save(H/'checkpoint.json',dict(slug=s,revision='v1',status='local-review-ready',video=project['paths']['videoBurnedCaptions'],masterSha256=technical['verified']['captioned']['sha256'],reviewUrl=(O/'index.html').as_uri(),ledgerSha256=sha(H/'review-ledger.json'),wiki=cp['wiki'],wikiRelation='same lesson, existing companion',humanReview=False,uploadAuthorized=False,uploaded=False))
 print('complete',len(items),technical['verified']['captioned']['sha256'])
if __name__=='__main__':
 if sys.argv[1]=='prepare':prep()
 else:finalize()
