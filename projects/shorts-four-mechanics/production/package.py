from film import *
from html import escape as esc
from string import Template
titles=[
('슬라임 3마리를 그림 한 장으로 만드는 비밀 #게임개발 #인디게임 #픽셀아트 #도트 #유니티','Three Slimes, One Drawing? #GameDev #IndieGame #PixelArt #Unity #Animation','빨강을 파랑으로 바꿔도 눈은 왜 그대로일까요? 16×16 슬라임에서 픽셀마다 색을 저장하는 방식과 번호만 저장하는 방식을 비교합니다. 4비트 번호 256개는 128바이트, 16칸 RGB 색상표는 48바이트입니다. 0번은 투명으로 약속한 예시이며 파일 헤더와 압축은 계산에서 뺐습니다.','Why do the eyes stay put? Compare RGB and indexed pixels on a 16×16 slime. Packed indices take 128 bytes and a 16-entry RGB table takes 48. Slot zero means transparent. Headers and compression are excluded.'),
('똑같이 뛰었는데 오른쪽이 더 높아 보이는 이유 #게임개발 #인디게임 #카메라 #유니티 #게임수학','Same Jump, Different Height? #GameDev #IndieGame #Unity #Camera #GameMath','옥상 배달부의 똑같은 점프를 두 카메라로 따라갑니다. 거리에 비례해 따라가는 원리는 고정 간격마다 10%씩 이동하는 별도 계산 예시로 확인합니다. 마지막에는 열쇠를 줍는 동안 화면을 고정해 주는 데드 존을 살펴봅니다.','Two cameras follow one rooftop jump. A separate fixed-step graph shows 10% of the remaining distance. Watch the flag as the courier collects a key inside a dead zone.'),
('3D 숲을 옆에서 봤더니 버섯이 종이 한 장? #게임개발 #인디게임 #그래픽스 #유니티 #빌보드','A Forest of Flat Mushrooms? #GameDev #IndieGame #Graphics #Unity #Billboard','화면 위는 플레이 시점, 아래는 같은 장면을 지켜보는 시점입니다. 아래쪽 노란 선은 그림이 향하는 방향입니다. 별빛은 화면과 나란히, 반딧불은 카메라 위치를 향해, 버섯은 줄기 방향을 고정한 채로 회전합니다.','Two views of the same forest. Yellow lines show where the cards face. Compare screen-aligned stars, viewpoint-oriented fireflies and upright cylindrical billboards.'),
('귀에 닿았는데 왜 안 맞았지? 게임이 봐주는 순간 #게임개발 #인디게임 #게임기획 #유니티 #히트박스','That Hit the Ear. Why No Damage? #GameDev #IndieGame #GameDesign #Unity #Hitbox','전기 구슬과 귀가 닿아도 초록 상자 바깥이면 체력이 줄지 않습니다. 별을 줍는 범위, 노란 예고와 실제 위험 구간, 구르기 무적, 충돌 순간의 히트 스톱을 비교합니다. 판정 영역과 지속 시간은 이 시연에 맞춰 정한 값입니다.','Compare a near miss to a hit. We show a generous pickup area, a warning before an active hazard, invulnerability during a roll and a brief hit stop. The rules and timing belong to this example.')]
def metadata(k):
 ep=read(H/f'timeline-{k}.json');dest=O/k;meta=P/'publishing'/k;meta.mkdir(exist_ok=True,parents=True)
 src=R/'projects/shorts-gemini-live2d/publishing'
 ko,en,desc,eng=titles[int(k)-1]
 for lang,title,lead,first,last,credit in [('ko',ko,desc,'얌얌코딩은 DirectX','자료와 직접 녹화한 웹 시연','얌얌코딩 자체 Unity 예시와 도해 · Qwen3-TTS 내레이션 · FFmpeg 편집'),('en',en,eng,'Yamyam Coding —','References and web demos','Original Unity examples and diagrams by Yamyam Coding. Qwen3-TTS narration, FFmpeg edit.')]:
  s=(src/f'description.{lang}.txt').read_text('utf8')
  text=lead+'\n\n'+s[s.index(first):s.index(last)].strip()+'\n\n'+credit+'\n\n'+s[s.index('배경음악　' if lang=='ko' else 'Music　'):].strip()
  assert title.count('#')==5 and len(title)<=100
  for key,v in [('title',title),('description',text)]:
   for folder in [dest,meta]:(folder/f'{key}.{lang}.txt').write_bytes((v.strip()+'\n').encode())
 return dict(id=k,game=ep['game'],headline=ep['top']+' '+ep['bot'],ko=ko,en=en,description=desc,duration=round(ep['frames']/60,3))
def cover(k):
 ep=read(H/f'timeline-{k}.json');dest=O/k
 i={'01':1,'02':3,'03':3,'04':3}[k];c=ep['cues'][i]
 b=Image.fromarray(panel(k,i,c,c['count']//2 if k!='04' else 0,False))
 im=Image.new('RGB',(1080,1920),navy)
 y={'01':794,'02':720,'03':762,'04':708}[k];im.paste(b,(48,y))
 d=ImageDraw.Draw(im)
 for pos,title,col in [(y-175,ep['top'],white),(y-75,ep['bot'],gold)]:txt(d,540,pos,title,80,col,maxw=860)
 im.save(dest/'cover.jpg',quality=97,subsampling=0)
def page():
 items=[]
 for k in episodes:
  entry=metadata(k);d=O/k;cover(k);qa=read(H/f'qa-{k}.json')
  files={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted(d.iterdir()) if p.is_file()}
  assert all(qa[s]['sha256']==files[s+'.mp4']['sha256'] for s in ('clean','captioned'))
  entry.update(files=files,version='v1',check=qa,level=read(H/f'levels-{k}.json')['final'])
  items.append(entry)
 cards=[];rows=[]
 for v in items:
  k=v['id'];h=v['files']['captioned.mp4']['sha256'];dest=O/k
  rows.append(dict(id='SHORT-MECHANICS-'+k,slug=P.name+'-'+k,title=v['ko'],series='게임 속 숨은 규칙',productionStatus=f"{v['duration']:.2f}초 · 자체 Unity 시연 · 한영 자막 · v1",reviewStatus='PC 검수본 준비 · 사용자 검수 전',platformStatus='미업로드',reviewUrl=O.as_uri()+'/index.html#v'+k,evidence=[(H/'review-ledger.json').relative_to(R).as_posix(),(H/f'qa-{k}.json').relative_to(R).as_posix()]))
  links=''.join(f'<a href="{k}/{name}">{label}</a>' for name,label in [('captioned.mp4','자막 영상'),('clean.mp4','클린 영상'),('ko.srt','한글 자막'),('en.srt','영어 자막'),('cover.jpg','표지'),('','폴더')])
  details=''.join(f'<h4>{esc((dest/f"title.{lang}.txt").read_text("utf8"))}</h4><pre>{esc((dest/f"description.{lang}.txt").read_text("utf8"))}</pre>' for lang in ['ko','en'])
  cards.append(f'''<article id="v{k}"><video preload="none" controls playsinline poster="{k}/cover.jpg" src="{k}/captioned.mp4"></video>
<div><small>{k}　/　{esc(v['game'])}　·　{v['duration']:.2f}초</small><h2>{esc(v['headline'])}</h2><p>{esc(v['description'])}</p><nav>{links}</nav>
<p>1080 × 1920　·　60 fps　·　{v['level']['input_i']} LUFS　·　{v['level']['input_tp']} dBTP</p>
<details><summary>한영 제목과 전체 설명</summary>{details}</details><details><summary>검증 정보와 SHA-256</summary><pre>{esc(json.dumps(v['files'],ensure_ascii=False,indent=2))}</pre></details>
<label><input type="checkbox" id="check{k}"> 시청 완료</label><textarea id="memo{k}" placeholder="수정할 시간과 내용을 적어 두세요"></textarea></div></article>''')
 template=(H/'review.template.html').read_text('utf8')
 assert template.count('<!--cards-->')==1
 page_html=template.replace('<!--cards-->','\n'.join(cards))
 assert page_html.count('<video ')==len(episodes)==4
 (O/'index.html').write_text(page_html,'utf8')
 save(H/'worklist-rows.json',rows)
 ledger=read(H/'review-ledger.json');ledger.update(items=items,review=O.as_uri()+'/index.html',capture=sha(H/'capture.json'),reviewDateKst='2026-12-12',referenceReused=False,source='Original Unity scenes, procedural pixel assets, custom palette and graph panels',reviewScope='Local machine checks and sampled visual/audio review. No human approval. No upload.',fullRealTimePlayback=False)
 raw=read(Q/'readback-v2/short.asr-review.json')
 ledger.update(asr=[{key:s[key] for key in ('scene','similarity','differences')} for s in raw['scenes']],referenceMap=sha(H/'reference-map.json'),traceVerification=read(H/'trace-check.json'),audioReview='Heard the narration in segments, the three revised lines, and samples of final captioned masters. Differences include Korean numbers, spacing and particles. No real-time full playback.',visualReview='Sampled both pilots and Unity capture, tested all 130 cue edges, decoded both 60 fps streams for each episode and checked 375px samples and covers.')
 save(O/'review.json',ledger);save(H/'review-ledger.json',ledger)
 from offline_review import offline
 offline(O)
 save(H/'checkpoint.json',dict(status='local-review',review=ledger['review'],ledgerSha256=sha(H/'review-ledger.json'),voice=sha(H/'voice-proof.json'),clarity=sha(H/'clarity.json'),masters={x['id']:x['files']['captioned.mp4']['sha256'] for x in items},uploaded=False,humanReview=False))
 project=read(P/'project.json');project.update(status='local-review',revision='v1',humanReview=False,youtubeAuthorized=False,episodes=[r['reviewUrl'] for r in rows]);project['paths'].update(review=str(O/'index.html'));save(P/'project.json',project)
if __name__=='__main__':
 if 'meta' in sys.argv:
  for k in episodes:metadata(k)
 else:page()
