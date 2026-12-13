"""Resume after a resource change, skipping only intact surveys with matching audio and timing."""
from remaining import *
def check_saved(n,old):
 root=Q/f'{n:03}'
 assert old['survey']==sha(root/'reference-survey.json')
 assert list(old['signals'])==scope[n]['refs']
 for code,pin in old['signals'].items():
  f=CUE_DIR/(code+'-signals.json')
  assert sha(f)==pin['sha256']
  v=read(f)
  assert v['survey']==old['survey'] and v['episode']==n and v['ref']==code
  assert v['analyzer']==sha(P/'remaining.py') and v['automaticOnly']
  a=v['checkpoint']
  assert a['source']==q['sources'][code]['combinedSha']==sha(refs/source(code)['local'])
  assert a['sheet']==sha(root/f'ref-{code}-64.jpg')
  assert a['transcript']==sha(tr(code)) and a['audio']==sha(wav(code)) and len(a['times'])==64
  assert len(v['sound']['intervals'])==pin['frames']==64 and len(v['visualDifferences'])==63
 return old
def measure():
 disk();g=guard();ticket=g.SingleWorker(W/'remaining-worker.json');ticket.acquire()
 try:
  done,todo=outstanding()
  info=read(SUMMARY) if SUMMARY.exists() else {}
  if info:
   assert info['queue']==sha(P/'queue.json') and info['implementation']==sha(P/'remaining.py')
   previous=W/('reference-progress-'+sha(SUMMARY)[:16]+'.json')
   if not previous.exists():previous.write_bytes(SUMMARY.read_bytes())
   assert sha(SUMMARY)==sha(previous)
  cached={str(n):check_saved(n,info['analyzed'][str(n)]) for n in todo if str(n)in info.get('analyzed',{})}
  state=dict(queue=sha(P/'queue.json'),implementation=sha(P/'remaining.py'),driver=sha(Path(__file__)),completedBeforeRun=done,order=todo,sourceCount=sum(len(scope[n]['refs'])for n in todo),analyzed=cached,inspect={},phase='measure',newDeliveries=[])
  CUE_DIR.mkdir(exist_ok=True,parents=True)
  print('Verified prior topics',len(cached),'of',len(todo),flush=True)
  for n in todo:
   if str(n) in cached or (P/'delivery'/f'{n:03}.json').exists():continue
   state['active']=n;store(SUMMARY,state)
   while True:
    disk()
    try:
     with reserve(f'catalog-reference-{n}'):
      try:state['analyzed'][str(n)]=survey_topic(n)
      except (ValueError,KeyError,AssertionError,FileNotFoundError,EOFError)as ex:
       state['inspect'][str(n)]=dict(kind=type(ex).__name__,reason=str(ex)[:160])
    except RuntimeError as exc:
     if str(exc)!='Resource status changed before launch':raise
     print('Previous guard check expired before entry. Recheck after cooldown.',flush=True)
     time.sleep(12);continue
    break
   store(SUMMARY,state)
  state.update(active=None,phase='source-preparation-ended')
  store(SUMMARY,state);print('Source measurements',len(state['analyzed']),'inspect',state['inspect'],sha(SUMMARY))
 finally:ticket.close()
if __name__=='__main__':measure()
