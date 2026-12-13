"""Connect a locally verified 028 cut after three recorded comparisons. Preserve prior cuts."""
from verify028 import *
import edit028 as e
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
 assert len(split())==40 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(5679/60))<.001 and a['frames']==5679 and len(a['checks'])==120
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A17',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'028';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>레드 데드 리뎀션 2 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>94.650초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='21f94566b94f155b'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A17',)}
 assert rec['reviewed']==list(range(1,36))
 assert sha(b/'pilot.json')==read(P/'trials/028.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==1853 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==1058
 assert sha(P/'rush028.py')==game['impl']
 assert engine['shown']==4621 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360' and win['lastPts']-win['firstPts']==256*(win['last']-win['first'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=28,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=5679/60,version='v1 · 굽이와 등대, 표지 사이의 시간',reviews=summary,holds=[],files=files,frames=5679,unityFrames=4621,unityImages=1853,gameFrames=1058,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=5679,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/028.json',d);print('Local packet',sha(P/'delivery/028.json'))


def check_master():
 check_inputs()
 assert h=='06c89dcaaf9ddc5f32e93944eb1f50f2ab5f38140307f82078faa6336aa0c6d8'
 assert sha(P/'trials/028-assembly-source.json')=='49291122c5402c2355de5580d6ff1b63eac5617d9fe05265f4be16da282bb348'
 assert sha(P/'trials/028-reference-listening.json')=='2ddc88fb56facc4395e7f894e2c9b9e2353248b38edf9847b369bc4af5c6b095'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==57
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/028.json')['sha256'] and len(engine['identicalPilots'])==58
 voice=read(P/'trials/028-voice-gate.json')
 assert voice['reviewed']==list(range(1,36)) and not voice['holds']
 assert rec['rawSamples']==2098560 and [len(x['ids']) for x in voice['retakes']]==[9,5,2,1,1]
 notes=read(P/'trials/028-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 assert notes['transcript']==sha(Q/'reference/asr/A17.json')
 assert len(notes['order'])==len(plan['refmap']['A17'])==14
 assert sha(b/read(P/'trials/028.json')['proof'])==read(P/'trials/028.json')['sha256']
 assert e.key=='21f94566b94f155b'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid028.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='060591e280174cbb4831a9e20ecdbc67e3a183abd4363a6fa59084099e6d4cb6'
 assert sha(qa/'listen-24k.wav')=='fb582bd9d81e080b81805927c505652be9426a22e10caea455248f20e8fa0cad'
 assert read(qa/'levels.json')['frames']==5679*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==40
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1058 and len(game['previews'])==40
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['signalPairsChecked']==260 and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-4543200<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==35 and audit['records'][-1]['frames'][-1]==5679
 assert audit['method']==sha(P/'mix028.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==14 and len(report['sourceWindows'])==3
 assert report['cut']==game['decision'] and len(notes['audio']['intervals'])==8
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(5224,5678)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe028.cjs' if mode=='player' else f'probe028-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=195)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'028/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('028/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-028'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
