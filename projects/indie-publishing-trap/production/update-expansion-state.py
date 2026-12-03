from pathlib import Path
import json,hashlib,subprocess,importlib.util
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local'
read=lambda p:json.loads(p.read_text('utf8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
spec=importlib.util.spec_from_file_location('extra',P/'production/extend-cases.py');extra=importlib.util.module_from_spec(spec);spec.loader.exec_module(extra)
plan=read(P/'planning/production-plan.json')
for row in plan['chapters']:
 replacement=next((x for x in extra.rows if x['id']==row['id']),None)
 if replacement:
  assert row['lines']==replacement['lines'] and row['english']==replacement['english']
  for k in ['title','labels','notes']:row[k]=replacement[k]
save(P/'planning/production-plan.json',plan)
for fn in ['narration.ko.json','narration.spoken-ko.json','narration.en.json']:
 d=read(P/'script'/fn)
 for row in d['scenes']:row['title']=next(x['title'] for x in plan['chapters'] if x['id']==row['id'])
 save(P/'script'/fn,d)
out=['# 인디 퍼블리싱의 돈과 권리 — 전체 대본','','2026-12-03 · 네오위즈 출시 목록·개발사 재무·드래곤소드 경과 추가','']
for row in plan['chapters']:out+=['## '+row['id']+'. '+row['title'],'','\n\n'.join(row['lines']),'','화면: '+row['kind']+' — '+' → '.join(row['labels']),'강조: '+row['bottom'],'근거: '+', '.join(row['sources']),'']
(P/'planning/outline.md').write_text('\n'.join(out),'utf8')
media=read(P/'sources/media.json');data=read(L/'research/dragonsword.txt')['4570720']['data'];video=L/'assets/dragon.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]));v=probe['streams'][0]
assert (v['width'],v['height'])==(1920,1080)
record={'key':'dragon','appId':4570720,'game':'DragonSword: Awakening','developer':data['developers'],'publisher':data['publishers'],'url':'https://store.steampowered.com/app/4570720/','mediaUrl':data['movies'][3]['hls_h264'],'file':video.relative_to(R).as_posix(),'duration':float(probe['format']['duration']),'width':v['width'],'height':v['height'],'fps':v['r_frame_rate'],'bytes':video.stat().st_size,'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'role':'Post-dispute self-published Awakening identification, official Lute Gameplay Preview, intended range4–14s','rights':'Limited editorial criticism/analysis excerpt; no blanket reuse permission claimed','audio':'Video-only rendition; promotional music excluded','observedMotion':'pending native playback'}
media=[m for m in media if m['key']!='dragon']+[record]
for key,appid in [('skul',1147560),('sanabi',1562700),('shape',2444750)]:
 app=read(L/f'research/steam-{appid}.json')[str(appid)]['data']
 ss=L/f'assets/{key}-store-0.jpg'
 media=[m for m in media if m['key']!=key]+[{'key':key,'appId':appid,'game':app['name'],'url':f'https://store.steampowered.com/app/{appid}/','role':'Official screenshot identifying the documented sales case','rights':'Limited case commentary screenshot, not redistributed source asset','file':ss.relative_to(R).as_posix(),'sha256':hashlib.sha256(ss.read_bytes()).hexdigest(),'source':app['screenshots'][0]['path_full']}]
save(P/'sources/media.json',media)
cp=read(P/'production/checkpoint.json');cp.update(stage='expanded-narration-production',completed=['source verification including NEOWIZ and DragonSword','59 Korean/English paragraphs across30scenes','24 original and6 additional visual layouts internally viewed','wiki body and new case sections saved'],pending=['expanded voice generation','whole narration readback','measured final render and QA','wiki final frames','local final review']);save(P/'production/checkpoint.json',cp)
scope=read(P/'production/worklist-scope.json');scope['status']=cp['stage'];scope['latestUserAddition']='NEOWIZ catalog and sustainable developer results; Webzen/DragonSword dispute';save(P/'production/worklist-scope.json',scope)
row=read(P/'production/worklist-row.json');row.update(productionStatus='네오위즈·드래곤소드 반영 / 30장면·59문단 음성 제작 중',executionStatus=cp['stage'],reviewStatus='신규6장면 내부 화면 검수 / 최종본 검수 전');save(P/'production/worklist-row.json',row)
ledger=read(P/'production/review-ledger.json');ledger['reviews']=[r for r in ledger['reviews'] if r['stage']!='neowiz-dragon-expansion']+[{'stage':'neowiz-dragon-expansion','status':'research-script-preflight-internally-reviewed','newScenes':['03a','03b','03c','03d','13a','13b'],'scriptParagraphs':59,'catalog':'14 Steam released base games;10 other developer labels; not lifetime catalog or10independent firms','sustainability':'3 documented sales milestones and2 positive2025 operating results, neither is a livelihood success rate','dragon':'Feb27payment and July22injunction denial retained with both parties attributed; not a final merits judgment','visualReview':'All6posters opened; title, date wording and internal editorial wording corrected without changing narration','humanReview':False}];save(P/'production/review-ledger.json',ledger)
(L/'review/dragon-player.html').write_text('''<!doctype html><html lang="ko"><meta charset="utf-8"><title>드래곤소드 장면 검수</title><style>body{background:#101711;color:#eee;font:20px sans-serif}video{width:min(100%,1100px)}button{padding:16px;margin:8px}</style><h1>DragonSword: Awakening · 공식 Lute Gameplay Preview</h1><video id="v" controls preload="auto" src="../assets/dragon.mp4"></video><p><button onclick="v.currentTime=4;v.play()">4초부터 재생</button><button onclick="v.pause()">일시정지</button><output id="t"></output></p><script>v.ontimeupdate=()=>t.textContent=v.currentTime.toFixed(2)+'초 / '+v.duration.toFixed(2)+'초';</script></html>''','utf8')
print('Expanded project status, source inventory and preview prepared')
