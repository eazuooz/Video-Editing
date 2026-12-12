from common import *
def step(name,*args):
 subprocess.run([sys.executable,'-u','-X','utf8',str(X/f'{name}.py'),*args],check=True)
if __name__=='__main__':
 while not (X/'voice.json').exists():
  if not (W/'worker.json').exists():
   time.sleep(8)
   if not (X/'voice.json').exists():raise RuntimeError('Check narration first')
  time.sleep(4)
 while (W/'worker.json').exists():time.sleep(2)
 for k in episodes:
  step('render','finish',k)
  if not (X/'delivery.json').exists() or k not in read(X/'delivery.json'):step('package',k)
 if not (Q/'mix-asr/read.asr-review.json').exists():step('render','read')
 step('compare')
 step('audit2')
