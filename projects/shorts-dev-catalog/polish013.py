"""Second cut after the A01 comparison. Keep audio, voice, camera, timing and original cut immutable."""
import edit013 as e
import verify013 as v
from series import *
from PIL import Image
assert sha(P/'edit013.py')=='a7e5e5dbc29b5ad9258fc8bbbadde93cc0bdfa39abc1d8071c339a8d4818d881'
baseqa=e.qa
assert sha(baseqa/'validation.json')=='38f52c47dcc37c6bcfd209c15c863474b03668577cef5337801a0dea2161f90f'
first=read(baseqa/'validation.json');original=e.dest
assert all(sha(original/f)==h for f,h in first['files'].items())
version=sha(Path(__file__))[:16]
qa=e.qa=v.qa=e.b/('polish-'+version)
dest=e.dest=v.dest=W/('polish013-'+version)
e.badges.update({6:'다른 숫자 사이에서 산소 찾기',11:'한 단계에 한 가지 규칙',20:'조종석에 붙인 계기  →  몰입감',21:'대신 고개를 돌리면 시야 밖으로',22:'위험할 때만 시야에 추가 경고',23:'배경은 복잡해져도 경고는 중앙에',24:'색과 위치로 시선 모으기'})
e.sections.update({'D4':'조종석에 몰입하면서 위험도 보려면?','D5':'시선을 어디로 모을까?'})
basepanel=e.material
def revised(c,n):
 im=basepanel(c,n)
 if c['id'] in (1,2,3,25,26):
  # Use the same time sample, never redraw any digits.
  for source,target in [((220,800,390,922),(175,786,435,939)),((740,820,840,915),(708,784,872,940))]:
   im.paste(im.crop(source).resize((target[2]-target[0],target[3]-target[1]),Image.Resampling.LANCZOS),target)
 return im
e.material=revised
def run():
 e.check_inputs()
 assert sha(e.media/'master.m4a')==read(baseqa/'levels.json')['aac']
 store(qa/'levels.json',read(baseqa/'levels.json'))
 segs=e.captions()
 assert all(sha(dest/k)==first['files'][k] for k in ('ko.srt','en.srt'))
 if sys.argv[1:]==['preview']:e.pilot(segs)
 elif sys.argv[1:]==['encode']:
  assert (qa/'proof.jpg').exists()
  store(qa/'change.json',dict(source=sha(Path(__file__)),basis=sha(baseqa/'validation.json'),plan=e.h,firstFiles=first['files'],preview=sha(qa/'proof.jpg')))
  e.encode(segs)
 elif sys.argv[1:]==['verify']:
  assert sha(Path(__file__))==read(qa/'change.json')['source']
  v.run()
  latest=read(qa/'validation.json')
  assert latest['audio']==first['audio']
  print('Same AAC decoded audio and KO/EN cues',version)
 else:raise ValueError('preview, encode or verify')
if __name__=='__main__':run()
