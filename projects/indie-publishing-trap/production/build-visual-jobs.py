from pathlib import Path
import json,math,re
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';M=R/'motion-canvas/src/projects/indie-publishing-trap';M.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(p.read_text('utf-8'))
rows=read(P/'planning/production-plan.json')['chapters'];tf=L/'narration/indie-publishing-trap.timing.json';timing=read(tf) if tf.exists() else None
sf=L/'edit/speech-map.json';speech=read(sf)['scenes'] if sf.exists() else None
aliases=read(P/'script/pronunciation.json')['aliases']
def norm(s):
 for a,b in sorted(aliases.items(),key=lambda x:len(x[0]),reverse=True):s=re.sub(re.escape(a),lambda _:b,s,flags=re.I)
 return re.sub(r'[^가-힣a-z0-9]','',s.lower())
def fs(p):return '/@fs/'+p.as_posix()
jobs=[];cursor=0
images={'01':'slotbound-store-0.jpg','02':'slotbound-store-1.jpg','12':'northend-store-0.jpg','13':'industry-store-0.jpg','20':'slotbound-store-1.jpg','21':'northend-store-1.jpg'}
names={'slotbound':'Slotbound','northend':'Northend Tower Defense','industry':'Rise of Industry'}
for i,row in enumerate(rows):
 entries=[e for e in timing['entries'] if e['scene_id']==row['id']] if timing else []
 if timing:
  ne=[e for e in timing['entries'] if i+1<len(rows) and e['scene_id']==rows[i+1]['id']]
  end=ne[0]['start'] if ne else max(timing['duration_seconds'],entries[0]['start']+10)
  frames=round(end*60)-cursor
 else:frames=math.ceil(max(12,sum(len(x) for x in row['lines'])/7)*60)
 moving=row.get('moving');lead=moving[2] if moving else 0;duration=frames/60-lead;assert duration>2,(row['id'],duration)
 cues=[0,duration*.24,duration*.48,duration*.74]
 if speech:
  sm=next(x for x in speech if x['id']==row['id']);cues=[0]
  for phrase in row['markers']:
   at=sm['normalizedText'].find(norm(phrase));assert at>=0,(row['id'],phrase)
   cues.append(max(0,min(duration-.6,sm['starts'][at]-sm['origin']-lead-.15)))
 img=images.get(row['id']);image=fs(L/'assets'/img) if img else None
 d={k:row[k] for k in ['kind','title','labels','notes','bottom']};d.update(headline=row['title'],duration=duration+.1,image=image,cueTimes=cues,id=row['id'],kicker='인디게임 퍼블리싱 · 돈과 권리')
 if img:d['imageLabel']=names[img.split('-')[0]]+' · 공식 게임 화면'
 if row['id'] in ['08','09','10','11']:d['kicker']='가상 계약 예시 · 특정 회사의 조건이 아닙니다'
 if row['id']=='12':d['kicker']='개발자 공개 정산 · 달러 · 반올림한 자체 보고'
 if row['id']=='13':d['kicker']='개발자 공개 회고 · 달러 · 회사 수입과 운영비'
 (M/f"s{row['id']}.tsx").write_text("import {makeScene2D} from '@motion-canvas/2d';\nimport {visual} from './visuals';\nexport default makeScene2D(function*(view){yield* visual(view,"+json.dumps(d,ensure_ascii=False)+");});\n",'utf-8')
 (M/f"s{row['id']}-project.ts").write_text("import {makeProject} from '@motion-canvas/core';\nimport scene from './s"+row['id']+"?scene';\nexport default makeProject({scenes:[scene]});\n",'utf-8')
 jobs.append({'id':row['id'],'name':f"indie-publishing-s{row['id']}",'frames':frames-round(lead*60),'sceneFrames':frames,'moving':moving,'route':f"/src/projects/indie-publishing-trap/s{row['id']}-project.ts",'startFrame':cursor,'diagram':d});cursor+=frames
(L/'visual-jobs.json').write_text(json.dumps({'measured':bool(timing),'totalFrames':cursor,'jobs':jobs},ensure_ascii=False,indent=2)+'\n','utf-8')
print('Prepared',len(jobs),'measured',bool(timing),'seconds',cursor/60)
