from pathlib import Path
import json,math,re,sys,hashlib
import runpy
alignment_equivalences=runpy.run_path(str(Path(__file__).with_name('alignment-text.py')))['alignment_equivalences']
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';M=R/'motion-canvas/src/projects/indie-publishing-trap';M.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(p.read_text('utf-8'))
rows=read(P/'planning/production-plan.json')['chapters'];preflight='--preflight' in sys.argv
tf=L/'narration/indie-publishing-trap.timing.json';timing=read(tf) if tf.exists() and not preflight else None
sf=L/'edit/speech-map.json';speech=read(sf)['scenes'] if sf.exists() and not preflight else None
aliases=read(P/'script/pronunciation.json')['aliases']
markers={
 '01':[None,'돈이 들어오고','잘 팔려도','계약 전에'],
 '02':[None,'그 돈이 회사에 들어온','비용을 다 쓴 뒤','먼저 계약의'],
 '03':['레드브릭하우스는','인디케이터는','스마일게이트의','지원 신청과'],
 '03a':[None,'열네 편','그 열 편에는','대표 흥행작'],
 '03b':['스컬은','산나비는','셰이프 오브 드림즈는','세 팀이라는'],
 '03c':['리자드스무디는','사우스포게임즈는','영업이익은','계약할 때는'],
 '03d':[None,'자체 개발 여섯 프로젝트','자카자네의','이런 발굴과'],
 '04':[None,'퍼블리싱은','돈의 관점에서','투자 기회를'],
 '05':[None,'다음 게임에도','잘 팔리는','사업으로 넓히느냐'],
 '06':['퍼블리셔는','작은 개발팀은','추가 정산이','서로 다른 목표'],
 '07':['알에스는','엠지는','먼저 받은 돈은','회수가 끝날'],
 '08':['소비자 결제액이','환불과','플랫폼 수수료를','직접 출시해도'],
 '09':[None,'선급 개발비','배분할 금액은','오 대 오로'],
 '10':[None,'일억 오천만 원을 더한','삼억 오천만 원입니다','대표 개인의'],
 '11':[None,'같은 매출에서','배분할 돈이','누가 예산을'],
 '12':['총매출이','현지 세금 전에는','개인 몫은','공제 전체'],
 '13':['회사가 약','결국 십사만','아이피를','매출, 회사 수입'],
 '13a':[None,'육십 퍼센트','이월 이십칠일','돈을 나중에'],
 '13b':['가처분을 신청','칠월 이십이일','다음 날','그래서 금액만'],
 '14':[None,'마케팅입니다','집행 채널과','그 비용을'],
 '15':[None,'전 세계','후속작','다음 작품의 선택권'],
 '16':[None,'완료 기준이','팀의 월급과','빌드별 검수'],
 '17':[None,'마지막 플랫폼','지역과 플랫폼별','교차 회수'],
 '18':['판매량과 할인','회수 비용이','몇 달에 한 번','합계 숫자만으로'],
 '19':[None,'나갈 수 있는지','시정 기간과','종료 뒤'],
 '20':[None,'필요한 서비스만','전체 수익 배분','선택도 있습니다'],
 '21':[None,'실제 담당 인력','계약했던 개발사','내어 주는 몫'],
 '22':['선지급금과','아이피와','실패했을 때','누가 마련할지'],
 '23':['퍼블리셔가 사업을','중요한 자산','다음 게임을','사인보다'],
 '24':['공제와','현금 흐름','실행 의무','이 세 가지'],
}
def norm(s):
 for a,b in sorted(aliases.items(),key=lambda x:len(x[0]),reverse=True):s=re.sub(re.escape(a),lambda _:b,s,flags=re.I)
 return alignment_equivalences(s)
def fs(p):return '/@fs/'+p.as_posix()
jobs=[];cursor=0
images={'01':'northend-store-0.jpg','12':'northend-store-0.jpg','13':'industry-store-0.jpg','20':'slotbound-store-1.jpg','21':'northend-store-1.jpg'}
names={'slotbound':'Slotbound','northend':'Northend Tower Defense','industry':'Rise of Industry'}
for i,row in enumerate(rows):
 if row.get('visualMarkers'): markers[row['id']]=row['visualMarkers']
 entries=[e for e in timing['entries'] if e['scene_id']==row['id']] if timing else []
 if timing:
  ne=[e for e in timing['entries'] if i+1<len(rows) and e['scene_id']==rows[i+1]['id']]
  end=ne[0]['start'] if ne else max(timing['duration_seconds'],entries[0]['start']+10)
  frames=round(end*60)-cursor
 else:frames=math.ceil(max(12,sum(len(x) for x in row['lines'])/7)*60)
 moving=row.get('moving');lead=moving[2] if moving else 0;duration=frames/60-lead;assert duration>2,(row['id'],duration)
 cues=[0,duration*.24,duration*.48,duration*.74]
 for phrase in markers[row['id']]:assert phrase is None or norm(phrase) in norm(' '.join(row['lines'])),(row['id'],phrase)
 if speech:
  sm=next(x for x in speech if x['id']==row['id']);cues=[]
  for phrase in markers[row['id']]:
   if phrase is None:cues.append(0);continue
   at=sm['normalizedText'].find(norm(phrase));assert at>=0,(row['id'],phrase)
   cues.append(max(0,min(duration-.6,sm['starts'][at]-sm['origin']-lead-.15)))
 img=images.get(row['id']);image=fs(L/'assets'/img) if img else None
 d={k:row[k] for k in ['kind','title','labels','notes','bottom']};d.update(headline=row['title'],duration=duration+.1,image=image,cueTimes=cues,id=row['id'],kicker='인디게임 퍼블리싱 · 돈과 권리')
 if row['id']=='03b':d['images']=[fs(L/'assets'/f'{x}-store-0.jpg') for x in ['sanabi','unsouled','shape']]
 if row['id']=='03c':d['kicker']='고용노동부 2026년 확정 공고 · 가상 팀의 인건비 기준'
 if row['id']=='03d':d['kicker']='NEOWIZ 공식 사업 자료 · ZAKAZANE 계약 발표 2024.11'
 if row['id'] in ['13a','13b']:d['kicker']='드래곤소드 · 2026년 지급 및 퍼블리싱 권한 분쟁'
 if img:d['imageLabel']=names[img.split('-')[0]]+' · 공식 게임 화면'
 if row['id'] in ['08','09','10','11']:d['kicker']='정산 구조 설명을 위해 설정한 가상 계약과 팀'
 if row['id']=='12':d['kicker']='개발자 공개 정산 · 달러 · 반올림한 자체 보고'
 if row['id']=='13':d['kicker']='개발자 공개 회고 · 달러 · 회사 수입과 운영비'
 module='visuals-v3' if row['kind'].endswith('-v3') else 'visuals'
 comment=('// visual-module-sha256: '+hashlib.sha256((M/(module+'.tsx')).read_bytes()).hexdigest()+'\n') if module=='visuals-v3' else ''
 (M/f"s{row['id']}.tsx").write_text(comment+"import {makeScene2D} from '@motion-canvas/2d';\nimport {visual} from './"+module+"';\nexport default makeScene2D(function*(view){yield* visual(view,"+json.dumps(d,ensure_ascii=False)+");});\n",'utf-8')
 (M/f"s{row['id']}-project.ts").write_text("import {makeProject} from '@motion-canvas/core';\nimport scene from './s"+row['id']+"?scene';\nexport default makeProject({scenes:[scene]});\n",'utf-8')
 jobs.append({'id':row['id'],'name':f"indie-publishing-s{row['id']}",'frames':frames-round(lead*60),'sceneFrames':frames,'moving':moving,'route':f"/src/projects/indie-publishing-trap/s{row['id']}-project.ts",'startFrame':cursor,'spokenRevealMarkers':markers[row['id']],'diagram':d});cursor+=frames
(L/'visual-jobs.json').write_text(json.dumps({'measured':bool(timing),'totalFrames':cursor,'jobs':jobs},ensure_ascii=False,indent=2)+'\n','utf-8')
print('Prepared',len(jobs),'measured',bool(timing),'seconds',cursor/60)
