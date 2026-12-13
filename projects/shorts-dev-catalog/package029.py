"""Connect a locally verified 029 cut after three recorded comparisons. Preserve prior cuts."""
from verify029 import *
import edit029 as e
import html,urllib.parse
from html.parser import HTMLParser
from PIL import Image
class Links(HTMLParser):
 def __init__(self):super().__init__();self.paths=[]
 def handle_starttag(self,tag,attrs):
  for k,value in attrs:
   if k in ('href','src','poster'):
    assert value.startswith('file:///')
    self.paths.append(Path(urllib.parse.unquote(urllib.parse.urlparse(value).path).lstrip('/')))
def proof(name,rec):
 if name.is_file():assert read(name)==rec
 else:store(name,rec)
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==37 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(5185/60))<.001 and a['frames']==5185 and len(a['checks'])==111
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A19',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'029';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>프래그마타 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>86.417초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
 for name in check['files']:
  page+='<a style="color:#79e3ce;padding:5px" href="'+(folder/name).as_uri()+'">'+html.escape(name)+'</a> '
 doc=folder/'player.html';content=(page+'</body></html>').encode()
 if not doc.exists():doc.write_bytes(content)
 assert doc.read_bytes()==content
 parsed=Links();parsed.feed(doc.read_text('utf8'))
 assert {f.name for f in parsed.paths}==set(check['files'])
 for file in parsed.paths:assert file.parent==folder and sha(file)==check['files'][file.name]
 return folder,dict(check['files'],**{'player.html':sha(doc)})
def release_local(validation,stages):
 assert sha(qa/'validation.json')==validation
 assert key=='251c651ad25d9c8e'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A19',)}
 assert rec['reviewed']==list(range(1,33))
 assert sha(b/'pilot.json')==read(P/'trials/029.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==1864 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==1456
 assert sha(P/'rush029.py')==game['impl']
 assert engine['shown']==3729 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000' and round(win['lastPts']*.06)-round(win['firstPts']*.06)==win['last']-win['first']
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=29,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=5185/60,version='v1 · 어깨를 넘는 긴 머리와 가닥의 굵기',reviews=summary,holds=[],files=files,frames=5185,unityFrames=3729,unityImages=1864,gameFrames=1456,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=5185,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/029.json',d);print('Local packet',sha(P/'delivery/029.json'))


def check_master():
 check_inputs()
 assert h=='2f22f3b500c3e3db004a89319692ada4650511fbca9efddab7ddafbb43a00e30'
 assert sha(P/'trials/029-assembly-source.json')=='30b57e2c37c6d34e10a6d855f72261ffef23a33474cfcf67642b2716be9ec55a'
 assert sha(P/'trials/029-reference-listening.json')=='42373d4d704815e71a6884e9da5aef22ca13d84619aad55551395d629d261ad4'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==55
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/029.json')['sha256'] and len(engine['identicalPilots'])==52
 voice=read(P/'trials/029-voice-gate.json')
 assert voice['reviewed']==list(range(1,33)) and not voice['holds']
 assert rec['rawSamples']==1916160 and [len(x['ids']) for x in voice['retakes']]==[2]
 notes=read(P/'trials/029-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 assert notes['transcript']==sha(Q/'reference/asr/A19.json')
 assert len(notes['order'])==len(plan['refmap']['A19'])==11
 assert sha(b/read(P/'trials/029.json')['proof'])==read(P/'trials/029.json')['sha256']
 assert e.key=='251c651ad25d9c8e'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid029.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='eff1343a6fbc18c2cff4fa58570b5ec441ef9221d6de6b117abd56de59891e4d'
 assert sha(qa/'listen-24k.wav')=='ce7b8be2895b235d229fd55bac2e7606479eb8522d5e8bcdfd7f2c4d03178a59'
 assert read(qa/'levels.json')['frames']==5185*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==37
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1456 and len(game['previews'])==54
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==459 and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-4148000<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==32 and audit['records'][-1]['frames'][-1]==5185
 assert audit['method']==sha(P/'mix029.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==11 and len(report['sourceWindows'])==5
 assert report['cut']==game['decision'] and len(notes['audio']['intervals'])==7
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(4678, 5184)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe029.cjs' if mode=='player' else f'probe029-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=195)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'029/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('029/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-029'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
