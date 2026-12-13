"""Connect a locally verified 038 cut after three recorded comparisons. Preserve prior cuts."""
from verify038 import *
import edit038 as e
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
 assert len(split())==60 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10315/60))<.001 and a['frames']==10315 and len(a['checks'])==180
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A33','C46'))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'038';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>호라이즌 제로 던 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>171.917초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='9f94b519b14e9ef4'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A33','C46')}
 assert rec['reviewed']==list(range(1,61))
 assert sha(b/'pilot.json')==read(P/'trials/038.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3586 and len(game['frames'])==757 and len(set(r['sourcePts'] for r in game['frames']))==380
 assert sha(P/'rush038.py')==game['impl']
 assert engine['shown']==9558 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/30000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert pts[::2]==list(range(pts[0],pts[-1]+1,1001)) and pts[1::2]==pts[::2][:len(pts)//2]
  assert all(src-pts[0]==((local*500+500)//1001)*1001 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=38,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10315/60,version='v1 · 하늘과 구름 · 여섯 면과 입체 구름의 일곱 실험',reviews=summary,holds=[],files=files,frames=10315,unityFrames=9558,unityImages=3586,gameFrames=757,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10315,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections={str(l['id']):written(l,'en') for l in plan['lines'] if written(l,'en')!=l['en']},humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/038.json',d);print('Local packet',sha(P/'delivery/038.json'))


def check_master():
 check_inputs()
 assert h=='4d1e6dff4335ca0dc738e4df33b1ed9dccad2677b94bd94300dc51f7e7b7d5c6'
 assert sha(P/'trials/038-assembly-source.json')=='9980bebe72d840cfed320f1e46f15acff8835b9800190bb3c8a3d1fb87e35450'
 assert sha(P/'trials/038-reference-listening.json')=='03bbdf98c9f22b3ca9e89e3934ebd640d6d277be6b9a6300dcd1873c06ce6210'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==243
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/038.json')['sha256'] and len(engine['identicalPilots'])==116
 voice=read(P/'trials/038-voice-gate.json')
 assert voice['reviewed']==list(range(1,61)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3901440
 notes=read(P/'trials/038-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('A33',13),('C46',18)]:
  assert notes['refs']==['A33','C46']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/038.json')['proof'])==read(P/'trials/038.json')['sha256']
 assert e.key=='9f94b519b14e9ef4'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid038.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='d9a6e1ec733ea131c1d72ac77246b23d9e7644a4029c80aa9bf931fa98337cef'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10315*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==60
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==757 and len(game['previews'])==42
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in (9,10,11,12,26,44,45,48,50,55,56)}
  assert set(a['flagPixels'])=={'0','100'} and set(a['landmarks'])=={'nearest0','nearest1','thin','dense','light','shade','day','night'} and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-8252000<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==60 and audit['records'][-1]['frames'][-1]==10315
 assert audit['method']==sha(P/'mix038.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==31 and len(report['sourceWindows'])==5
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']==plan['refmap']
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7651, 7760)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe038.cjs' if mode=='player' else f'probe038-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'038/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('038/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-038'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
