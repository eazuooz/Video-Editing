"""Resume the interrupted local audit. The original captioned decode completed."""
from verify044 import *

def run():
 doc=validate_encoded()
 assert sha(P/'verify044.py')=='0f9262e9cdb59ae371fba5e41d9abded58844819219802cbac7f1c62f7d1eb1f'
 assert sha(qa/'encoded.json')=='2110bdf2c494238db3b52a1314273d090f439872cf45a8b8b8ea897f7e09da21'
 assert not (qa/'validation.json').exists() and not (qa/'clean-audit.json').exists()
 assert sha(qa/'captioned-audit.json')=='dba57e6cd93876c6a346e4b569017b3158bf3fdb27059b91bdbaa5e2067a4fc1'
 a=read(qa/'captioned-audit.json')
 assert a['file']==doc['files']['captioned.mp4'] and a['sheet']==sha(qa/'captioned-decoded.jpg')
 assert a['frames']==6714 and a['sectionFramesChecked']==6125 and len(a['checks'])==141
 assert not a['captionMismatch'] and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
 with reserve('qa-044'):
  b=test_movie('clean',split())
  assert a['decodedAudio']==b['decodedAudio'] and a['frames']==b['frames']
  decoded=hashlib.sha256()
  with av.open(str(media/'master.m4a')) as src:
   for pcm in src.decode(audio=0):decoded.update(pcm.to_ndarray().tobytes())
  assert decoded.hexdigest()==a['decodedAudio']
  assert all(max(o['anchorMax'])<9 for o in [a,b])
  meta()
  store(qa/'validation.json',dict(encodedSha=sha(qa/'encoded.json'),captioned=sha(qa/'captioned-audit.json'),clean=sha(qa/'clean-audit.json'),audio=a['decodedAudio'],files={p.name:sha(p) for p in dest.iterdir() if p.is_file()},userApproved=False))
 print('Decoded both',sha(qa/'validation.json'))
if __name__=='__main__':run()
