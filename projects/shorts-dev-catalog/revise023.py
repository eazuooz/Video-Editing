"""Keep every original. Bind revised phrasing to the same tested camera experiments."""
from narrate import *
import copy
edits={
 6:('두 차 모두 반 초마다 파란 문을 지나요.', 'Both cars pass a blue gate every half second.'),
 8:('카메라가 담는 범위만 달라요. 이걸 시야각이라고 해요.', 'Only the extent of the view changes. We call it the field of view.'),
 9:('멀리 보이는 파란 기둥은 조금씩 커집니다.', 'The distant blue posts grow a little at a time.'),
 23:('길 양옆에 있는 붉은 줄과 흰 줄을 보세요.', 'Look at the red and white stripes beside the road.'),
 25:('멈춰 보면 줄이 여기서 저기로 툭 옮겨 가죠.', 'Step through the pictures and the stripe jumps from here to there.'),
 26:('이번에는 줄이 지나간 길도 한 장에 담아 볼게요.', 'Now we capture the path of the stripe in a single picture.'),
 31:('뒤에서 따라가면 차는 화면 가운데에 남아요.', 'When we follow the car, it stays in the middle of the picture.'),
 33:('옆에서는 카메라가 멈춰 있죠. 그래서 차의 움직임이 잘 보여요.', 'The roadside camera stays still. That makes the movement of the car easier to see.'),
 35:('속도계를 가려도 길가가 스치는 걸 보면 빠르다는 게 느껴지죠?', 'Even with the speedometer hidden, the roadside rushing by can make the ride feel fast.')
}
def revise():
 n=23;root=Q/'023';pin='68098e22154f110df3ba6983327b5d269976a1f51b0a57f8af177c7880329a11'
 old,h=locked(n)
 assert h=='a4f0b8ec3452471ea1f40c949a5124ad5c210db31e90de67c20316b00285ba55'
 proof=proofpath(n,h);assert sha(proof)==pin
 v=verify(n,h);trial=P/'trials/023.json';bridge=root/'pilot.json'
 directory=root/('blind-'+pin[:20]);audit=directory/'audit.json'
 assert sha(audit)=='2f1c7e94abca5025a7be3b73251a82f39b1fa75a27fcc488e404bfdb8a9c92f1'
 assert all(sha(directory/k)==d for k,d in read(audit)['files'].items())
 mon=root/('monitor-'+pin[:20]);meta=mon/'inputs.json'
 assert sha(meta)=='982a3f638040481c7a2227e4bcd84bc17806437475df7e789e0660477d8ba518'
 assert read(meta)['monitor']==sha(mon/'line-monitor.wav')
 assert sha(bridge)==read(trial)['pilotSha'] and read(trial)['lockedPlan']==h
 before={}
 for src,dest in [(planpath(n),P/'drafts/023-voice-1.json'),(bridge,root/'bridge-voice-1.json'),(trial,root/'trial-voice-1.json')]:
  if not dest.exists():
   with dest.open('xb') as f:f.write(src.read_bytes())
  assert sha(src)==sha(dest)
  before[dest.name]=sha(dest)
 new=copy.deepcopy(old)
 for i,(ko,en) in edits.items():
  assert new['lines'][i-1]['id']==i
  new['lines'][i-1].update(ko=ko,en=en)
 assert [l['id']for l,m in zip(new['lines'],old['lines'])if l!=m]==list(edits)
 check(n,new,inventory())
 review=dict(priorPlan=h,firstVoice=pin,audit=sha(audit),ids=list(edits),before=before,
  reason='6·8·23·26·31·33번은 발화 후반부 음량이 작아졌다. 9번의 문과 분, 25번의 건너뜁니다, 35번 숫자의 첫소리가 모호해 더 쉬운 표현으로 바꾼다. 시야각·문 통과 시간과 노출 실험은 유지한다.',
  levelChange={str(i['id']):i['secondMinusFirst'] for i in read(audit)['items']if 'decline' in i['check']},
  listened=dict(monitor=sha(meta),segments=read(meta)['starts'],extra=[28.9,72.9,94,109.1,120.95,15.9,22.5,79.1,102.7],rawSamples=v['samples'],fullMix=False,humanReview=False))
 record=root/'pickup-voice-1.json'
 assert not record.exists() or read(record)==review
 store(record,review)
 prior=read(bridge);info=read(trial)
 assert sha(planpath(n))==h
 store(planpath(n),new);updated=sha(planpath(n))
 prior.update(planSha=updated,revision=review);store(bridge,prior)
 info.update(lockedPlan=updated,pilotSha=sha(bridge),revision=review);store(trial,info)
 assert locked(n)[1]==updated and not proofpath(n,updated).exists()
 print('Revised',list(edits),updated,sha(record))
if __name__=='__main__':revise()
