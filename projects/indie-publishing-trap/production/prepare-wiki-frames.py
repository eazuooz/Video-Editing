"""Extract original explanatory diagrams from the measured clean master."""
from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';W=L/'wiki-critical-v3';W.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text('utf8'))
master=L/'edit/indie-publishing-trap.clean.mp4';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobs=read(L/'visual-jobs.json');assert jobs['measured']
items=[('03c','2026년 월 환산 최저임금을 기준으로 가상 팀3명이36개월 일한 임금은232,943,040원. 비임금 비용과 추가 고용비용은 별도.'),('10','가상 계약: 선급금 포함 총유입3.5억원에서3명3년의 임금 기준을 확보하면, 다른 비용 지출 전 약1.17억원이 남는다.')]
records=[]
for sid,caption in items:
 j=next(x for x in jobs['jobs'] if x['id']==sid);origin=2+j['startFrame']/60+(j['moving'][2] if j['moving'] else 0)
 t=origin+max(j['diagram']['cueTimes'])+1;file=W/f'diagram-{sid}.jpg'
 assert t<2+(j['startFrame']+j['sceneFrames'])/60
 if not file.exists():subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(master),'-frames:v','1','-q:v','2',str(file)],check=True)
 records.append({'scene':sid,'file':file.relative_to(R).as_posix(),'timeSeconds':t,'sha256':sha(file),'caption':caption,'rights':'Original YamyamCoding explanatory diagram; no third-party gameplay image in extracted frame','modified':False})
(P/'production/wiki-frames-v3.json').write_text(json.dumps({'master':master.relative_to(R).as_posix(),'masterSha256':sha(master),'frames':records},ensure_ascii=False,indent=2)+'\n','utf8')
print('Prepared2current final-master explanatory frames')
