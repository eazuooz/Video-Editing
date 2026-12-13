"""Keep every original. Bind revised phrasing to the same tested camera experiments."""
from narrate import *
import copy
edits={
 2:('구두가 높아지면 키도 커질까요?', 'Will taller heels make the character taller?'),
 7:('이번엔 몸을 통째로 올려 보죠.', 'Now lift the whole body.'),
 9:('보이세요? 엉덩이와 의자 사이에 이렇게 틈이 남아요.', 'See the gap? The hips now hover above the same seat.'),
 11:('팔을 다시 굽히니까 손잡이에 닿네요.', 'Bend the arm again. The hand reaches the knob.'),
 13:('이번엔 두 사람이 손뼉을 마주칩니다.', 'Now the two characters clap hands.'),
 19:('원래 사십이 센티미터였죠. 구두를 신으면 삼십사 센티미터예요.', 'It measured 42 centimeters. In heels it measures 34.'),
 21:('이번엔 걸어 볼까요?', 'Now what happens when we walk?'),
 22:('발이 기울면 발끝까지의 가로 거리는 줄어들어요.', 'Tilt the foot and the horizontal distance to the toe shrinks.'),
 24:('발끝부터 맞춰 볼게요. 무릎은 그다음에 굽혀요.', 'Place the toe on the mark first. Then bend the knee.')
}
pickup={
 4:('엉덩이가 의자에 닿고, 신발도 바닥에 붙었죠.', 'The hips meet the seat. Both shoes touch the floor.'),
 13:('그럼 둘이 손뼉을 치면 어떨까요?', 'What happens when two people clap hands?')
}
def revise():
 n=25;root=Q/'025'
 old,h=locked(n)
 if h=='dc4eea45ab9bd4e99d7535400ffdd4c55ef0cf60c19c745db461faf8a5c019dc':
  pin='44bc0e874d1d90e6776faab1f66b11ae11a1ad938761e923cce465e78fcc87a3'
  revision=2;changes=pickup
  auditSha='244e5cb217f94b80ded26c79b1bc306fb376b6f36188a9ac1ce1efd750e47503'
  monitorSha='c0613b89d6cceaee1200a417f872fad1c89d167a3d14c673a7249f59a8f3e7a8'
 else:
  assert h=='74f7d195970f54ba6615c3dcde028c4c4e56ec51acd14e05d121e0f40747a783'
  pin='2baa958c6fa96e04ea5c0db1565c70cdffcd6c9b1002ad8511e8c32b06454cf1'
  revision=1;changes=edits
  auditSha='13536e3d3f7df85f74898ee1d15aab8e38b805d83f3031ba19c4547ed52fa23f'
  monitorSha='faa282edb6e63fe578c00e7c0b4c550266a477f7c6f54c2186c06d3aaa82216e'
 proof=proofpath(n,h);assert sha(proof)==pin
 v=verify(n,h);trial=P/'trials/025.json';bridge=root/'pilot.json'
 directory=root/('blind-'+pin[:20]);audit=directory/'audit.json'
 assert sha(audit)==auditSha
 assert all(sha(directory/k)==d for k,d in read(audit)['files'].items())
 mon=root/('monitor-'+pin[:20]);meta=mon/'inputs.json'
 assert sha(meta)==monitorSha
 assert read(meta)['monitor']==sha(mon/'line-monitor.wav')
 assert sha(bridge)==read(trial)['pilotSha'] and read(trial)['lockedPlan']==h
 before={}
 for src,dest in [(planpath(n),P/f'drafts/025-voice-{revision}.json'),(bridge,root/f'bridge-voice-{revision}.json'),(trial,root/f'trial-voice-{revision}.json')]:
  if not dest.exists():
   with dest.open('xb') as f:f.write(src.read_bytes())
  assert sha(src)==sha(dest)
  before[dest.name]=sha(dest)
 new=copy.deepcopy(old)
 for i,(ko,en) in changes.items():
  assert new['lines'][i-1]['id']==i
  new['lines'][i-1].update(ko=ko,en=en)
 assert [l['id']for l,m in zip(new['lines'],old['lines'])if l!=m]==list(changes)
 check(n,new,inventory())
 review=dict(priorPlan=h,firstVoice=pin,audit=sha(audit),ids=list(changes),before=before,
  reason='2번의 굽만큼이 군만큼처럼 이어져 들렸고 9번은 생기죠가 댕기죠로 들렸다. 19번의 모형과 22번의 잰 거리는 인식 혼동이 있었다. 7·11·13·21·24번은 후반 중앙값이 5dB 넘게 낮아져 짧은 동작 단위로 다시 썼다. 같은 모형의 실험 순서와 수치를 유지한다.',
  levelChange={str(i['id']):i['secondMinusFirst'] for i in read(audit)['items']if 'decline' in i['check']},
  listened=dict(monitor=sha(meta),segments=read(meta)['starts'],extra=[],rawSamples=v['samples'],fullMix=False,humanReview=False))
 if revision==2:
  review['reason']='새 9문장 검수 후 13번의 후반 변화 −6.18dB, 4번의 상대 음량 +5.01dB를 확인했다. 두 위치의 접촉과 손뼉 동작을 더 또렷한 문장으로 교체한다.'
 record=root/f'pickup-voice-{revision}.json'
 assert not record.exists() or read(record)==review
 store(record,review)
 prior=read(bridge);info=read(trial)
 assert sha(planpath(n))==h
 store(planpath(n),new);updated=sha(planpath(n))
 prior.update(planSha=updated,revision=review);store(bridge,prior)
 info.update(lockedPlan=updated,pilotSha=sha(bridge),revision=review);store(trial,info)
 assert locked(n)[1]==updated and not proofpath(n,updated).exists()
 print('Revised',list(changes),updated,sha(record))
if __name__=='__main__':revise()
