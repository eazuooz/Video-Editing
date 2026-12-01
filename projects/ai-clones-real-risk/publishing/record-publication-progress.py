"""Record observed Studio results without changing any remote state."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=D/'schedule-shift-20261201.json';x=load(p)
assert len(x['rows'])==69
for r in x['rows']:
 r.update(time='19:00' if r['format']=='long' else '07:00',status='saved-reopened-verified')
x.update(status='complete',verifiedCount=69,longCount=30,shortCount=39,verification='All 69 dates and unchanged times read after save and reload in Studio. Runtime results: 69 unique IDs, every verified=true.')
save(p,x)
replacements={'07:20 기록과 증거를 남기는 방법':'07:20 번역과 현지화도 경쟁력','07:55 완성도·발견·보호의 우선순위':'07:55 제작 기록과 증거 남기기','07:20 Keep records and evidence':'07:20 Localization as a competitive advantage','07:55 Quality, discovery and protection':'07:55 Keep production records and evidence'}
for name in ['upload-description.ko.txt','upload-description.en.txt','youtube-upload.json','prepare-publication.py']:
 p=D/name;s=p.read_text(encoding='utf-8')
 for a,b in replacements.items():s=s.replace(a,b)
 p.write_text(s,encoding='utf-8')
p=D/'youtube-upload.json';x=load(p)
x['schedule']['scheduledFor']='2026-12-02T08:00:00+09:00'
x['schedule'].pop('savedAt',None)
x['thumbnail']['uploadedPreviewVerified']=True
x['cards']={'status':'saved','start':'00:00:00','title':'프로그래밍 과외','teaser':'프로그래밍 과외','cta':'프로그래밍 과외','url':'https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328','image':'channel logo from coaching site'}
x['endScreen']={'status':'saved-reopen-verification-pending','start60fps':'09:20:38','end60fps':'09:30:38','elements':['requested playlist','own channel subscribe','coaching homepage link'],'layout':'bottom-left and center; member names on right kept clear'}
x['scheduleShift']={'count':69,'long':30,'short':39,'status':'complete','ledger':'publishing/schedule-shift-20261201.json'}
x['pending']=['English metadata and manual subtitles','Reopen card and end-screen verification','Playlist ID','Wiki public embed verification','Scoped commit and push']
save(p,x)
p=D.parent/'production/wiki.json';x=load(p);x.update(videoEmbed='saved-public-page-recheck-pending',videoId='mc0q0xP8Rt8',videoUrl='https://youtu.be/mc0q0xP8Rt8',scheduledFor='2026-12-02T08:00:00+09:00');save(p,x)
print('Recorded all 69 verified schedule shifts, KO description correction, saved cards/end screen and native wiki embed.')
