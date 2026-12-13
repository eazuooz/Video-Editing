"""Keep every original. Bind revised phrasing to the same tested camera experiments."""
from narrate import *
import copy
edits={
 5:('칸을 나눠도 테두리는 네모 그대로예요.', 'Divide the tiles. The outline is still a square.'),
 6:('왼쪽 한 칸을 빼면 바다가 안으로 들어와요.', 'Remove a tile on the left and the sea flows in.'),
 8:('더 작은 칸으로 반복할수록 해안선이 구불구불해져요.', 'Repeat on smaller tiles and the coastline bends into more bays and headlands.'),
 9:('뜨거운 사막 바로 옆이 눈밭이라면 어떨까요?', 'What if snow lay right next to a hot desert?'),
 13:('해변에는 모래를 깔고, 섬에서 바다로 강을 이어요.', 'Add sand to the beach. Run a river from inland to the sea.'),
 19:('산 하나도 가까이 보면 작은 골이 보이죠?', 'Look closer at the mountain. See the little dips?'),
 33:('표면의 점 하나 아래에 천장과 바닥이 모두 보이죠?', 'See the ceiling and the floor beneath a single point on the surface?')
}
pickup={13:('모래 해변까지 강을 이어 볼게요.', 'Let’s extend the river to the sandy beach.')}
take3={13:('노란 띠는 모래사장이에요. 파란 줄은 바다로 흐르는 강이죠.','The yellow strip is a sandy beach. The blue line is a river flowing into the sea.')}
def revise():
 n=24;root=Q/'024'
 old,h=locked(n)
 if h=='57c5b2e340c11cbf33df99e9b6d13caca0499906504df48224be6bee1454b1f7':
  pin='035b921646cdba8c89741e8dd7518a64c29aed453c0cfddbdd46407f1ce2ffed'
  revision=3;changes=take3
  auditSha='7474614efcaa2ecd6469d62c04f21aeaa385d282c3a91178799887dcfe17e45a'
  monitorSha='3e042a02ef5d1dcdba8c7e1feecbffc6351227b50e59ab26bf32238a89c33adb'
 elif h=='5800cee19a1d1f42262c81b251aec033e7e4f3c065c5f1abb7dd0c044378bbfa':
  pin='4209f0c9c1308e3dfdfe28405c024caafebfd6c53b70d7db919c8498830f85a2'
  revision=2;changes=pickup
  auditSha='a701a58aa86776757d9523c72f4191332818b8b0d0cb97f9bfadd3fbd641c3dd'
  monitorSha='11ce2f5906776d784bb7d0cc51b4b50b060d1bc3c5256b081899e08d16342f11'
 else:
  assert h=='bf24edf947996c1eb2d49e92139392c0613a2ee0cae84a8b1d7c6ba643998eb2'
  pin='837e99627d7d993dfab39463e7675d46e110ae41aab8e98189d220ecfc7c16fb'
  revision=1;changes=edits
  auditSha='f765a6e8e1ee96b7e6088ec02b9bfd76cb56d4b9d3d8d4766ce8db52d786cba0'
  monitorSha='59eb3710feb2dc1a4738141685955b739fee58a2b4b7782fcaad9899acb9de13'
 proof=proofpath(n,h);assert sha(proof)==pin
 v=verify(n,h);trial=P/'trials/024.json';bridge=root/'pilot.json'
 directory=root/('blind-'+pin[:20]);audit=directory/'audit.json'
 assert sha(audit)==auditSha
 assert all(sha(directory/k)==d for k,d in read(audit)['files'].items())
 mon=root/('monitor-'+pin[:20]);meta=mon/'inputs.json'
 assert sha(meta)==monitorSha
 assert read(meta)['monitor']==sha(mon/'line-monitor.wav')
 assert sha(bridge)==read(trial)['pilotSha'] and read(trial)['lockedPlan']==h
 before={}
 for src,dest in [(planpath(n),P/f'drafts/024-voice-{revision}.json'),(bridge,root/f'bridge-voice-{revision}.json'),(trial,root/f'trial-voice-{revision}.json')]:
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
  reason='5·6·9·13·19번 후반 중앙값이 5dB 넘게 낮아졌다. 8번에서 만과 곶이 한 단어처럼 이어져 들리고, 33번의 첫 감탄사가 들리지 않아 뜻이 잘 드러나는 문장으로 바꾼다. 해안의 두 모양은 6·7번이 각각 보여 준다.',
  levelChange={str(i['id']):i['secondMinusFirst'] for i in read(audit)['items']if 'decline' in i['check']},
  listened=dict(monitor=sha(meta),segments=read(meta)['starts'],extra=[],rawSamples=v['samples'],fullMix=False,humanReview=False))
 if revision==2:
  review['listened']['extra']=[127.7]
  review['reason']='13번의 후반 변화가 −5.06 dB, 다른 문장의 중앙값과 차이가 +5.29 dB다. 모래 해변과 강이 만나는 모습을 한 동작으로 설명한다. 34번은 마지막 하죠까지 확인했다.'
 if revision==3:
  review['listened']['extra']=[]
  review['reason']="13번에서 모래가 모레로 인식되고 후반 중앙값도 −9.14 dB로 낮아졌다. 모래사장과 강을 색으로 가리키면서 두 문장으로 구분한다."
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
