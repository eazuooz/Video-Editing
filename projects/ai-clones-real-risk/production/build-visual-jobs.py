from pathlib import Path
import json,math,subprocess,re
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';L=P/'production/local';M=R/'motion-canvas/src/projects/ai-clones-real-risk'
rows=json.loads((P/'planning/production-plan.json').read_text('utf-8'))['chapters'];timingfile=L/'narration/ai-clones-real-risk.timing.json'
timing=json.loads(timingfile.read_text('utf-8')) if timingfile.exists() else None
speechfile=L/'edit/speech-map.json'
speech=json.loads(speechfile.read_text('utf-8'))['scenes'] if speechfile.exists() else None
aliases=json.loads((P/'script/pronunciation.json').read_text('utf-8'))['aliases']
def norm(s):
 for a,b in sorted(aliases.items(),key=lambda x:len(x[0]),reverse=True):s=re.sub(re.escape(a),lambda _:b,s,flags=re.I)
 return re.sub(r'[^가-힣a-z0-9]','',s.lower())
# Reveal at the actual spoken idea. Earlier ideas remain visible when a moving
# game example gives way to its still-frame analysis.
markers={
 '01':[None,'복제하기 어려운 경험','필요한 만큼 공개하고','지키면서 완성하는'],
 '02':[None,'여기서 따져볼','피드에 자주 보인다는',None],
 '03':['물고기를 집었을','새로운 종류가','배를 확장할','그래서 먼저'],
 '04':[None,'스팀 상점 페이지','위시리스트나 데모','공개를 미루는'],
 '05':['고양이의 모습','가구 배치','카페를 꾸미는','그림과 소리와 조작'],
 '06':['기다림','입력 순간','성공 후 반응','플레이어가 좋아할 이유'],
 '07':['분류에서 끝나지','다른 바다로','배와 도구를','바로 이 연결'],
 '08':['헷갈렸던 부분','바뀐 결과를','다음 버전에서','공개 시점은'],
 '09':[None,'내가 작성한 코드','국내 게임 판례',None],
 '10':[None,'두 번째 묶음','빌드에서 제외','완성된 데모 묶음'],
 '11':['중간 코드를','C++ 코드로','네이티브 코드로','하지만 이 변환이'],
 '12':[None,'암호화 키를 넣은','언리얼 엔진에는','인덱스는'],
 '13':[None,'팔라는 말이','아이템 이름','AI 번역을 써도'],
 '14':['날짜가 남은 작업 파일','버전 관리 기록','배포했던 빌드를','실제 침해가'],
 '15':[None,'재미가 드러나는','배포할 데모는','함께 가야'],
 '16':[None,'필요한 만큼 공개하고','배포 파일과 기록','지키면서 완성하는'],
}
def fs(p):return '/@fs/'+str(p).replace('\\','/')
assets=L/'assets'
definitions=[
 ('stack',['규칙을 따라 만들기','계속 켜게 만드는 이유','지키면서 완성하기'],'fish-frame-2.jpg',[]),
 ('risk',[],'',[]),
 ('stack',['집었을 때의 반응','다음 목표 · 새 발견','배를 키울 이유'],'fish-store-0.jpg',[]),
 ('path',['실제 재미 보여주기','상점 · 태그 정리','위시리스트 · 데모'],'',['어떤 행동이 재미있나','관심 있는 사람과 만남','출시까지 연결']),
 ('stack',['고양이 · 가구 배치','움직임 · 꾸미는 선택','같은 분위기로 정리'],'cafe-store-2.jpg',[]),
 ('feedback',[],'acnh-frame-wait.jpg',[]),
 ('stack',['분류한 결과','새 바다 · 섬 탐험','배 · 도구 개선'],'fish-frame-4.jpg',[]),
 ('stack',['헷갈린 부분을 발견','변경 결과를 공유','다음 버전을 기대'],'cafe-store-1.jpg',[]),
 ('rights',[],'',[]),
 ('demo',[],'',[]),
 ('compile',[],'',[]),
 ('engines',[],'',[]),
 ('localization',[],'fish-store-1.jpg',[]),
 ('evidence',[],'',[]),
 ('path',['경험 완성','선택해서 공개','파일 · 기록 관리'],'',['계속할 이유를 설계','피드백과 발견의 기회','배포 범위 · 근거']),
 ('recap',['경험 완성','선택해서 공개','파일 · 기록 관리'],'',['플레이어가 좋아할 이유','보여 줄 가치가 있는 장면','필요한 자료만 배포']),
]
motion={'01':('fish',0,19.5),'05':('cafe',11.4,12.5),'06':('acnh',0,19.0),'07':('fish',21,21.0)}
jobs=[];cursor=0
for row_index,(row,(kind,labels,img,notes)) in enumerate(zip(rows,definitions)):
 entries=[e for e in timing['entries'] if e['scene_id']==row['id']] if timing else []
 if timing:
  # Quantize global scene boundaries, not every duration independently. This
  # prevents accumulated frame rounding from moving speech across scene cuts.
  next_entries=[e for e in timing['entries'] if row_index+1<len(rows) and e['scene_id']==rows[row_index+1]['id']]
  end_seconds=next_entries[0]['start'] if next_entries else timing['duration_seconds']
  if row['id']=='16':end_seconds=max(end_seconds,entries[0]['start']+10)
  end_frame=round(end_seconds*60)
  frames=end_frame-cursor
 else:
  frames=math.ceil(max(22,sum(len(x) for x in row['lines'])/8)*60)
 duration=frames/60
 moving=motion.get(row['id']);lead=moving[2] if moving else 0
 visualdur=duration-lead
 assert visualdur>2, ('Narration too short for selected before/action/result; recut by meaning, never stretch',row['id'],duration,lead)
 second=(entries[1]['start']-entries[0]['start']) if len(entries)>1 else duration*.5
 cues=[0,max(.8,min(visualdur*.28,second-lead)),visualdur*.58,visualdur*.82]
 if speech:
  sm=next(s for s in speech if s['id']==row['id']);cues=[]
  for phrase in markers[row['id']]:
   if phrase is None:cues.append(0);continue
   pos=sm['normalizedText'].find(norm(phrase));assert pos>=0,(row['id'],phrase)
   cues.append(max(0,min(visualdur-.6,sm['starts'][pos]-sm['origin']-lead-.15)))
 d={'kind':kind,'headline':row['title'],'duration':visualdur+.1,'image':fs(assets/img) if img else None,'labels':labels,'notes':notes,'cueTimes':cues,'kicker':'AI 시대의 게임 개발 · 개념 해설'}
 if kind=='feedback':d['phaseImages']=[fs(assets/f'acnh-frame-{name}.jpg') for name in ['wait','catch','show']]
 if img:d['imageLabel']=('모여봐요 동물의 숲' if img.startswith('acnh') else 'Desktop Cat Cafe' if img.startswith('cafe') else 'Way Too Many Fish!')+' · 정지 화면 분석'
 if kind=='path' and row['id']=='04':d['bottom']='숨기면 발견과 피드백의 기회도 줄어든다'
 if row['id']=='07':d['bottom']='분류한 결과가 다음 항해의 이유가 된다'
 scene=M/f"s{row['id']}.tsx";scene.write_text("import {makeScene2D} from '@motion-canvas/2d';\nimport {visual} from './visuals';\nexport default makeScene2D(function*(view){yield* visual(view,"+json.dumps(d,ensure_ascii=False)+");});\n",'utf-8')
 entry=M/f"s{row['id']}-project.ts";entry.write_text("import {makeProject} from '@motion-canvas/core';\nimport scene from './s"+row['id']+"?scene';\nexport default makeProject({scenes:[scene]});\n",'utf-8')
 jobs.append({'id':row['id'],'name':f"ai-clones-s{row['id']}",'frames':frames-round(lead*60),'sceneFrames':frames,'moving':moving,'route':f"/src/projects/ai-clones-real-risk/s{row['id']}-project.ts",'startFrame':cursor,'diagram':d});cursor+=frames
(L/'visual-jobs.json').write_text(json.dumps({'measured':timing is not None,'totalFrames':cursor,'jobs':jobs},ensure_ascii=False,indent=2)+'\n','utf-8')
print('Prepared',len(jobs),'measured',timing is not None,'seconds',cursor/60)
