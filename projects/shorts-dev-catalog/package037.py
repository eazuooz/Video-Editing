"""Connect a locally verified 037 cut after three recorded comparisons. Preserve prior cuts."""
from verify037 import *
import edit037 as e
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
 assert len(split())==32 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(6764/60))<.001 and a['frames']==6764 and len(a['checks'])==96
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A31',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'037';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>트랙매니아 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>112.733초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='25307d469c4fb61e'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A31',)}
 assert rec['reviewed']==list(range(1,33))
 assert sha(b/'pilot.json')==read(P/'trials/037.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2949 and len(game['frames'])==1193 and len(set(r['sourcePts'] for r in game['frames']))==1193
 assert sha(P/'rush037.py')==game['impl']
 assert engine['shown']==5571 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert len(pts)==len(set(pts)) and all(y-x in (16,17) for x,y in zip(pts,pts[1:]))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=37,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=6764/60,version='v1 · 적응형 음악 · 한 마디와 도착 신호',reviews=summary,holds=[],files=files,frames=6764,unityFrames=5571,unityImages=2949,gameFrames=1193,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=6764,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections={str(l['id']):written(l,'en') for l in plan['lines'] if written(l,'en')!=l['en']},humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/037.json',d);print('Local packet',sha(P/'delivery/037.json'))


def check_master():
 check_inputs()
 assert h=='9e83d58959203252bd228d3e45e53c752305368e11a73ef9c9d18d4ce86f852b'
 assert sha(P/'trials/037-assembly-source.json')=='546cef9a2cf1b5d22ba08089bb260297b11fe9f4158b996cf434e9a0c4164fb2'
 assert sha(P/'trials/037-reference-listening.json')=='725a5d58c2828751d520ba2e054e7c30abad604468d5024f40ec7fcddce0cf36'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==157
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/037.json')['sha256'] and len(engine['identicalPilots'])==56
 voice=read(P/'trials/037-voice-gate.json')
 assert voice['reviewed']==list(range(1,33)) and not voice['holds']
 assert rec['rawSamples']==1929600 and [len(x['ids']) for x in voice['retakes']]==[10]
 notes=read(P/'trials/037-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('A31',14)]:
  assert notes['refs']==[code]
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/037.json')['proof'])==read(P/'trials/037.json')['sha256']
 assert e.key=='25307d469c4fb61e'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid037.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='3a3ce1dec8c946281a1333ce252d28cc9c157f677fc1a0382e0be5b7b89bdc10'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==6764*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==32
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1193 and len(game['previews'])==96
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==1500 and a['sideFrames']=={str(i):cues[i-1]['exampleFrames'] for i in (7,17,20,24,29)}
  assert len(a['flagPixels'])==4 and len(a['landmarks'])==8 and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-5411200<1024
 isolation=read(qa/'music-check.json')
 assert isolation['aac']==read(qa/'levels.json')['aac'] and isolation['source']==sha(P/'music_check037.py')
 assert len(isolation['tracks'])==5 and all(x['correlation']>.99 and x['peakLag']==0 for x in isolation['tracks'])
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==32 and audit['records'][-1]['frames'][-1]==6764
 assert audit['method']==sha(P/'mix037.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==14 and len(report['sourceWindows'])==5
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and len(notes['timing']['A31'])==14
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6408, 6559)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe037.cjs' if mode=='player' else f'probe037-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=195)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'037/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('037/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-037'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
