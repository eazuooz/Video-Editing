from pathlib import Path
import json,math,subprocess
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';L=P/'production/local';M=R/'motion-canvas/src/projects/ai-clones-real-risk'
rows=json.loads((P/'planning/production-plan.json').read_text('utf-8'))['chapters'];timingfile=L/'narration/ai-clones-real-risk.timing.json'
timing=json.loads(timingfile.read_text('utf-8')) if timingfile.exists() else None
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
 d={'kind':kind,'headline':row['title'],'duration':visualdur+.1,'image':fs(assets/img) if img else None,'labels':labels,'notes':notes,'cueTimes':cues,'kicker':'AI 시대의 게임 개발 · 개념 해설'}
 if kind=='feedback':d['phaseImages']=[fs(assets/f'acnh-frame-{name}.jpg') for name in ['wait','catch','show']]
 if img:d['imageLabel']=('모여봐요 동물의 숲' if img.startswith('acnh') else 'Desktop Cat Cafe' if img.startswith('cafe') else 'Way Too Many Fish!')+' · 정지 화면 분석'
 if kind=='path' and row['id']=='04':d['bottom']='숨기면 발견과 피드백의 기회도 줄어든다'
 scene=M/f"s{row['id']}.tsx";scene.write_text("import {makeScene2D} from '@motion-canvas/2d';\nimport {visual} from './visuals';\nexport default makeScene2D(function*(view){yield* visual(view,"+json.dumps(d,ensure_ascii=False)+");});\n",'utf-8')
 entry=M/f"s{row['id']}-project.ts";entry.write_text("import {makeProject} from '@motion-canvas/core';\nimport scene from './s"+row['id']+"?scene';\nexport default makeProject({scenes:[scene]});\n",'utf-8')
 jobs.append({'id':row['id'],'name':f"ai-clones-s{row['id']}",'frames':frames-round(lead*60),'sceneFrames':frames,'moving':moving,'route':f"/src/projects/ai-clones-real-risk/s{row['id']}-project.ts",'startFrame':cursor,'diagram':d});cursor+=frames
(L/'visual-jobs.json').write_text(json.dumps({'measured':timing is not None,'totalFrames':cursor,'jobs':jobs},ensure_ascii=False,indent=2)+'\n','utf-8')
print('Prepared',len(jobs),'measured',timing is not None,'seconds',cursor/60)
