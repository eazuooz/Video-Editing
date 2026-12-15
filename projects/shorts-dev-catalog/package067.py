"""Connect a locally verified 067 cut after three recorded comparisons. Preserve prior cuts."""
from verify067 import *
import edit067 as e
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
EN={'10': 'Trace a line from that point on screen', '11': 'to where it meets the ground.', '27': 'I’ll move just the cursor closer.', '31': 'Both clicks aimed in the same direction.', '40': 'It rises with the ground,', '41': 'and drops when the ground slopes down.', '49': 'The gap above the ground must stay fixed.', '54': 'From above it lines up with the guide.', '55': 'See the gap when I tilt the camera?', '63': 'So I split the screen into two views.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='85db687fa1bf624bd5cdc0e8a91a0754299d0ca9f2ececc76b89eab3fb8ecbae'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='4e7a4319d41f76f952dca3029c392d3839bab64e0dbcc6bd532c3e1e2d8d78ec'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==67 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8123/60))<.001 and a['frames']==8123 and len(a['checks'])==201
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B08',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=67,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'067';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>리그 오브 레전드 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='2d2d2cee5e42ecbf'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B08',)}
 assert rec['reviewed']==list(range(1,68))
 assert sha(b/'pilot.json')==read(P/'trials/067.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3085 and len(game['frames'])==1638 and len(set(r['sourcePts'] for r in game['frames']))==1638
 assert sha(P/'rush067.py')==game['impl']
 assert engine['shown']==6485 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a ==256 for a,b in zip(pts,pts[1:]))
  assert all(abs((src-pts[0])*60-local*15360)==0 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=67,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8123/60,version='v1 · 비탈길의 높이가 헷갈리는 이유',reviews=summary,holds=[],files=files,frames=8123,unityFrames=6485,unityImages=3085,gameFrames=1638,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8123,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/067.json',d);print('Local packet',sha(P/'delivery/067.json'))


def check_master():
 check_inputs()
 assert h=='06e2c192c302b1d67e8171d01004db6326600843ef0367f861a9b2a64f3dde7e'
 assert sha(P/'trials/067-assembly-source.json')=='cc3aa0b6f2b1c5f27ffeba824712e034df18ad638553b689485afbc924b7fb43'
 assert sha(P/'trials/067-reference-listening.json')=='f9eadda8fe173b55a847a5fc80099955c1b086170337e52a412f87c99842b973'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==605
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/067.json')['sha256'] and len(engine['identicalPilots'])==511
 voice=read(P/'trials/067-voice-gate.json')
 assert voice['reviewed']==list(range(1,68)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2709120
 notes=read(P/'trials/067-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B08',16)]:
  assert notes['refs']==['B08']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/067.json')['proof'])==read(P/'trials/067.json')['sha256']
 assert e.key=='2d2d2cee5e42ecbf'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid067.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='dec29fb937776bdfa1cbc6545e493fcc651919dfb17aa1ddbe4fdfaeec7bc566'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8123*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==67
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1638 and len(game['previews'])==83
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==6485
  gate=a['landmarks']
  from score067 import TICKS,pose,span
  assert len(gate)==len(a['projectedPixels'])==55 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=span(i)[1];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','firefly','pitch','terrain','ground','click','guide'))
   assert all(0<=x<902 and 0<=y<902 and v<17 for x,y,v in z['parts'].values())
  def point(i):return gate[str(i)]['measurement']
  def pos(i,k):return point(i)['parts'][k][:2]
  def gap(i):return pos(i,'sideFloor')[1]-pos(i,'sideBug')[1]
  assert gap(5)<0 and gap(15)<0 and gap(17)>230 and gap(29)<0
  for i in (24,30,43,67):assert pos(i,'sideBug')==pos(i,'sideFlower')
  assert point(27)['click']==2 and point(30)['click']==8
  assert 169<=pos(48,'sideBug')[1]-pos(47,'sideBug')[1]<=171
  assert pos(54,'mainBug')==pos(54,'mainFlat') and pos(55,'mainBug')[1]-pos(55,'mainFlat')[1]>100
  assert point(52)['firefly']==point(54)['firefly']==point(55)['firefly']
  assert pos(54,'sideBug')==pos(55,'sideBug') and point(67)['guide']=='split'
  assert a['motionFrames']==sum(a['sideFrames'].values())
  assert a['colorSamples']==sum(count*len(point(int(code))['parts']) for code,count in a['sideFrames'].items())
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==67 and audit['records'][-1]['frames'][-1]==8123
 assert audit['method']==sha(P/'mix067.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6890, 7087)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe067.cjs' if mode=='player' else f'probe067-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'067/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('067/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-067'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
