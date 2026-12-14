"""Amend only reviewed lines, retaining the originals and their matching pilot bridge."""
from narrate import *
import copy
def revise(n,record):
 assert 52<=n<=204 and n in scope
 root=Q/f'{n:03}'
 old,h=locked(n)
 revision=record['revision']
 assert h==record['priorPlan'] and revision>=1
 changes={int(k):v for k,v in record['lines'].items()}
 pin=record['voice'];monitorSha=record['monitor'];auditSha=record['audit']
 proof=proofpath(n,h);assert sha(proof)==pin
 v=verify(n,h);trial=P/f'trials/{n:03}.json';bridge=root/'pilot.json'
 directory=root/('blind-'+pin[:20]);audit=directory/'audit.json'
 assert sha(audit)==auditSha
 assert all(sha(directory/k)==d for k,d in read(audit)['files'].items())
 mon=root/('monitor-'+pin[:20]);meta=mon/'inputs.json'
 assert sha(meta)==monitorSha
 assert read(meta)['monitor']==sha(mon/'line-monitor.wav')
 assert sha(bridge)==read(trial)['pilotSha'] and read(trial)['lockedPlan']==h
 before={}
 for src,dest in [(planpath(n),P/f'drafts/{n:03}-voice-{revision}.json'),(bridge,root/f'bridge-voice-{revision}.json'),(trial,root/f'trial-voice-{revision}.json')]:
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
  reason=record['reason'],
  levelChange={str(i['id']):i['secondMinusFirst'] for i in read(audit)['items']if 'decline' in i['check']},
  listened=dict(monitor=sha(meta),segments=read(meta)['starts'],extra=record['extraListens'],rawSamples=v['samples'],fullMix=False,humanReview=False))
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
if __name__=='__main__':
 n,i=map(int,sys.argv[1:]);assert n in scope and 52<=n<=204 and 1<=i
 spec=read(P/f'trials/{n:03}-voice-edit-{i}.json');assert spec['revision']==i
 revise(n,spec)
