"""Extract original explanatory diagrams from the measured clean master."""
from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';W=L/'wiki';W.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text('utf8'))
master=L/'edit/indie-publishing-trap.clean.mp4';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobs=read(L/'visual-jobs.json');assert jobs['measured']
items=[('03c','개발사 이익은 판매량이나 개인 월급과 다르다. 2025년 회사 전체 매출·영업이익을 비교한 영상 화면.'),('09','가상 계약: 공제와 선급금·합의 비용의 회수가 끝난 뒤 남은3억을50%로 나눈다. 출시 후 추가 정산은1.5억이다.'),('13b','드래곤소드: 지급·해지 분쟁 뒤 출시 금지 가처분과 자체 출시로 이어진 경과. 가처분 기각과 본안의 확정판결은 구분한다.')]
records=[]
for sid,caption in items:
 j=next(x for x in jobs['jobs'] if x['id']==sid);origin=2+j['startFrame']/60+(j['moving'][2] if j['moving'] else 0)
 t=origin+max(j['diagram']['cueTimes'])+1;file=W/f'diagram-{sid}.jpg'
 assert t<2+(j['startFrame']+j['sceneFrames'])/60
 if not file.exists():subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(master),'-frames:v','1','-q:v','2',str(file)],check=True)
 records.append({'scene':sid,'file':file.relative_to(R).as_posix(),'timeSeconds':t,'sha256':sha(file),'caption':caption,'rights':'Original YamyamCoding explanatory diagram; no third-party gameplay image in extracted frame','modified':False})
(P/'production/wiki-frames.json').write_text(json.dumps({'master':master.relative_to(R).as_posix(),'masterSha256':sha(master),'frames':records},ensure_ascii=False,indent=2)+'\n','utf8')
print('Prepared3final-master explanatory frames')
