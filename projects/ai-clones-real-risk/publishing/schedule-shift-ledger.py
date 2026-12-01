from pathlib import Path
from datetime import date,timedelta
import json
D=Path(__file__).resolve().parent
longs='oMdJs2fFnWc quCPht9lvE8 S8H4GHSLMsw 7sCfXJiLPRg WSliRWlkKEY wsUtovhaado f7un7rBl24E XNKEAUHyGjk G3aQDpwqMro 9tPjrIf4b7g _NvlqXhk0d8 ZTw3CrsxpAE 4bh4TqO-6z8 9OMsNJmNJOc j8tuJjwRAoo zfu7yweY-qM lzQCbYsNqvw 2pfBCxuD5_s Gyrfli2MfIc LDPoV-_lvtM jcvtCWLloB0 2fFhlO8MJLw rebLTXaIsVY -xHiQSTr6WU KZ4U_XIEUpU Vq7Rr0D5suM b1J1pYmy6Ho Z2snynFBmRw Z3k9mCqAYAo xnHwog1-OCE'.split()
shorts='9TmlMNgFN2E 03rT1FDP27k M3Q7ysueEgU q2lpw6HNByg zR5-iQ9nIDA 9mBmCLDc3EE ZsoLl6bu6Vk MEXlUsJyMKI m95IuwAmIck SMQhZ3uEG-A 1sgr-yYQEec qcTNMQtEDRk saNDjy-u7k0 Hdw4rH31GQQ 0Pf1E9xlemc zHAegytZlQs 0MOQxMIBw3c W6YX6LuNrmo ZBhsmYi3PHw _DTvR5YQOGw WLDq7RuwJ1M -pnn2GOaoF0 SSu5F6KxGZs s-NVurwRfU4 OEBLanCLDsI 942oFT_ThWs rTmhf9OFIgE v1huWJITvx0 z-najERDyNw VGTN38gIToQ xnm65vtuZgI AVSn31MyQNk ePrn5SfHnoQ 9ehTmMDzfHk UK9Xz1mae9A N7A92W0x_RE byvYTXomnD8 fQeUWZ8K3Sg iCSlhglVklY'.split()
if __name__=='__main__':
 f=D/'schedule-shift-20261201.json'
 assert not f.exists(),'Do not overwrite a live ledger'
 rows=[]
 for kind,ids,anchor in [('long',longs,date(2026,12,30)),('short',shorts,date(2027,1,9))]:
  for i,id_ in enumerate(ids):
   before=anchor-timedelta(days=i);verified=kind=='long' or id_=='iCSlhglVklY'
   rows.append({'id':id_,'format':kind,'url':f'https://studio.youtube.com/video/{id_}/edit','beforeDate':str(before),'afterDate':str(before+timedelta(days=1)),'time':('19:00' if kind=='long' else '07:00') if verified else None,'status':'saved-reopened-verified' if verified else 'pending','timezone':'Asia/Seoul'})
 f.write_text(json.dumps({'date':'2026-12-01','authorization':'All existing scheduled videos, including Shorts, shifted exactly one calendar day; preserve each time and order. Explicit user request.','initialInventoryCount':69,'newVideoExcluded':'mc0q0xP8Rt8','rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 u=D/'youtube-upload.json';x=json.loads(u.read_text(encoding='utf-8'));x.update(status='scheduled-platform-followups-in-progress',videoId='mc0q0xP8Rt8',url='https://youtu.be/mc0q0xP8Rt8',studioUrl='https://studio.youtube.com/video/mc0q0xP8Rt8/edit')
 x['schedule'].update(active=True,savedAt='2026-12-02T08:00:00+09:00',verifiedBy='Studio success dialog and reopened visibility panel')
 x['playlist'].update(name='게임 업계 이야기, 프로그래밍 이야기',created=True,visibility='public',status='selected-and-saved-id-pending')
 x['metadata']['containsSyntheticMedia']=True;x['subtitles'][0]['status']='published-manual-file';x['copyrightCheck']='complete-no-issues';x['adSuitability']={'selfRating':'none-of-the-above','submitted':True,'platformCheck':'complete-no-issues'}
 x['englishMetadata']['title']='What If AI Copies My Game? The Bigger Risk for Indie Developers'
 x['pending']=['English metadata and manual subtitles','Coaching card and final screen','Uploaded thumbnail visual verification','Finish shifting remaining 38 Shorts','Wiki video embed','Scoped commit and push']
 u.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Recorded 31 verified changes; 38 Shorts pending. New video scheduled.')
