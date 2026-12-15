"""Connect a locally verified 064 cut after three recorded comparisons. Preserve prior cuts."""
from verify064 import *
import edit064 as e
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
EN={str(i):v for i,v in e.english.items()}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='1231cb842d34334bdeb298da1237bfd6344c46dc180312fdc51a5318a9f3c664'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==EN.get(str(i),plan['lines'][i-1]['en'])
 return raw
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==74 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10002/60))<.001 and a['frames']==10002 and len(a['checks'])==222
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B02',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=74,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'064';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>몬스터 헌터 와일즈 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='c95496dbee2a0c0a'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B02',)}
 assert rec['reviewed']==list(range(1,75))
 assert sha(b/'pilot.json')==read(P/'trials/064.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3422 and len(game['frames'])==1770 and len(set(r['sourcePts'] for r in game['frames']))==1770
 assert sha(P/'rush064.py')==game['impl']
 assert engine['shown']==8232 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert all(abs((src-pts[0])*60-local*1000)<=20 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=64,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10002/60,version='v1 · 첫 물결만 멈추는 이유',reviews=summary,holds=[],files=files,frames=10002,unityFrames=8232,unityImages=3422,gameFrames=1770,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10002,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/064.json',d);print('Local packet',sha(P/'delivery/064.json'))


def check_master():
 check_inputs()
 assert h=='c71abca1df496bb2b688087e0da4eae3594dbcf94ef70385c6db1c2331343bd7'
 assert sha(P/'trials/064-assembly-source.json')=='50ac11991061c5d08ddfe2cb6e8c591c893c51303bac34ebf06beb5efb999d07'
 assert sha(P/'trials/064-reference-listening.json')=='90879d2f84e436fc37a8590d4f4cac91061d71888a2f54d05026df08aec9be18'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==659
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/064.json')['sha256'] and len(engine['identicalPilots'])==498
 voice=read(P/'trials/064-voice-gate.json')
 assert voice['reviewed']==list(range(1,75)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3471360
 notes=read(P/'trials/064-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B02',17)]:
  assert notes['refs']==['B02']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/064.json')['proof'])==read(P/'trials/064.json')['sha256']
 assert e.key=='c95496dbee2a0c0a'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid064.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='d941baf8845f62e02bddea26a5d369b2fb45b255f7a0c7d1bba80380ac355159'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10002*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==74
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1770 and len(game['previews'])==90
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==8232
  gate=a['landmarks']
  from score064 import TICKS,pose,span
  assert len(gate)==len(a['projectedPixels'])==62 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=span(i)[1];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   assert mark['measurement']=={k:end[k]for k in ('view','prior','cached','light','seconds','laneA','laneB','baseMs','prepMs','drawMs')}
   pt=[540,540]
   if i==19:
    from puddle064 import height
    pt=[540+(.625-.25)*540/.456,540-height(.625,0,end['seconds'])*math.cos(math.radians(41))*540/.456]
   if i in (67,68):pt=[237 if i==67 else 747,532]
   assert mark['point']==pt,(i,mark['point'],pt)
  def point(i):return gate[str(i)]['measurement']
  assert point(23)['light']==1 and point(24)['light']==-1
  assert point(59)['drawMs']+point(59)['prepMs']==28 and point(59)['baseMs']==10
  assert point(60)['prior']==59 and point(61)['cached']==61
  assert a['motionFrames']==sum(a['sideFrames'].values())
  assert a['colorSamples']>3000
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==74 and audit['records'][-1]['frames'][-1]==10002
 assert audit['method']==sha(P/'mix064.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==17 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(9702, 10001)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe064.cjs' if mode=='player' else f'probe064-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'064/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('064/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-064'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
