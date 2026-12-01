"""Stop only this task's failed unbounded ASR child; preserve all other apps."""
import psutil,json
result=[]
for p in psutil.process_iter(['pid','cmdline','memory_info']):
 try:
  args=' '.join(p.info['cmdline'] or [])
  if 'transcribe_reference.py' in args and 'ai-clones-real-risk' in args:
   result.append({'pid':p.pid,'rssGiB':round(p.info['memory_info'].rss/2**30,2)})
   p.terminate()
 except (psutil.NoSuchProcess,psutil.AccessDenied):pass
print(json.dumps({'stoppedOwnFailedAsr':result,'systemAvailableGiB':round(psutil.virtual_memory().available/2**30,2)}))
