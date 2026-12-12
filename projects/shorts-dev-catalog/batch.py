"""Single resumable catalog job. Only missing reference inputs are transcribed."""
from extract import *
def main():
 disk()
 g=guard();owner=g.SingleWorker(path=W/'batch.json');owner.acquire()
 try:
  log=W/'batch-progress.json'
  # A previous explicit foreground extract may still be collecting 013–016.
  while (W/'worker.json').exists():
   old=read(W/'worker.json')
   if not g.ours(old):raise RuntimeError('Unrecognized owner')
   if not g.alive(old) and not g.alive(old.get('child')):break
   time.sleep(5)
  summary()
  left=[k for k in codes if not valid(k)]
  for i in range(0,len(left),12):
   group=left[i:i+12]
   store(log,dict(phase='extract',current=group,remaining=len(left)-i,total=len(codes)))
   run(group)
   summary()
   if (P/'board.py').exists():
    subprocess.run([sys.executable,'-B','-X','utf8',P/'board.py'],check=True)
  assert all(valid(k) for k in codes)
  store(log,dict(phase='reference-asr-complete',remaining=0,total=len(codes),completedVideos=False))
 finally:owner.close()
if __name__=='__main__':main()
