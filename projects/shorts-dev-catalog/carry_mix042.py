"""Only the overlay changed. Keep the first edition and its blind word readings."""
from edit042 import *
oldkey='a3733c8a4473e6a1'
former=b/('edition-'+oldkey)
prevsrc=b/('assembly-source-'+oldkey+'.json')
assert sha(prevsrc)==rec['revisedFrom']['assembly']
oldrec=read(prevsrc)
for a in ('timing','capture','panels','voice','rawSamples','blindSha','plan','voiceGate'):assert oldrec[a]==rec[a]
assert sha(P/'edit042.py')==read(former/'encoded.json')['source']
lev=read(former/'levels.json')
assert lev['frames']==timeline['frames']*800 and lev['plan']==h and sha(M)==lev['music']
audiosrc=media.parent/oldkey
def duplicate(source,target,digest):
 assert sha(source)==digest
 target.parent.mkdir(parents=True,exist_ok=True)
 if not target.exists():
  with target.open('xb') as q,source.open('rb') as f:shutil.copyfileobj(f,q)
 assert sha(target)==digest
for f,name in [('master.m4a','aac'),('voice.wav','voice'),('mix.wav','mix'),('fx.wav','effect')]:duplicate(audiosrc/f,media/f,lev[name])
duplicate(former/'levels.json',qa/'levels.json',sha(former/'levels.json'))


def carry_readings():
 # Verified decoded sound from both video pairs must agree, including every boundary.
 check_inputs()
 assert sha(former/'subtitles.json')==sha(qa/'subtitles.json')
 assert read(former/'validation.json')['audio']==read(qa/'validation.json')['audio']
 for directory in [former,qa]:
  listen=read(directory/'listening-source.json')
  assert listen['file']==read(directory/'validation.json')['files']['captioned.mp4']
  assert listen['aac']==lev['aac'] and listen['pcm']==sha(directory/'listen-24k.wav')
  assert listen['source']==sha(P/'listen042.py')
 source=former/'mix-readback'
 target=qa/'mix-readback'
 audit=read(source/'audit.json')
 assert audit['method']==sha(P/'mix042.py')
 assert audit['copy']==sha(former/'listen-24k.wav')==sha(qa/'listen-24k.wav')
 assert audit['plan']==h and audit['audio']==lev['aac']
 assert audit['runner']==sha(R/'qwen3-tts/review_project_narration.py')
 for c,row in zip(cues,audit['records'],strict=True):
  assert row['frames']==[c['start'],c['start']+c['count']]
  name='asr/m%03d.json'%c['id']
  assert read(source/name)['audio_sha256']==row['audio']
  duplicate(source/name,target/name,audit['files'][name])
 duplicate(source/'mix.asr-review.json',target/'mix.asr-review.json',audit['files']['mix.asr-review.json'])
 # mix042 rebuilds the AAC chunks, compares their SHA values and measures levels again.
 out=qa/'carried.json'
 receipt=dict(edition=oldkey,assembly=sha(prevsrc),original=sha(source/'audit.json'),pcm=audit['copy'],
  corrected=sha(qa/'validation.json'),videoBefore=read(former/'listening-source.json')['file'],videoAfter=listen['file'],
  readings=len(cues),levels=sha(qa/'levels.json'),driver=sha(Path(__file__)))
 if not out.exists():store(out,receipt)
 assert read(out)==receipt
 print(sha(out))
if __name__=='__main__' and sys.argv[1:]==['readings']:carry_readings()
