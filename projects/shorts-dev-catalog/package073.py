"""Connect a locally verified 073 cut after three recorded comparisons. Preserve prior cuts."""
from verify073 import *
import edit073 as e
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
EN={'3': "Let's hang a bridge banner.", '7': 'While the line shows for 0.2 s,', '13': 'How much time per frame?', '17': 'Other tasks take 10 ms per frame.', '23': 'Copy the shape. Cut along the line.', '24': 'Group connected parts and redraw.', '27': 'It was straight before the wind.', '29': 'As the skeleton moves,', '31': 'We call it skinning.', '32': 'The old shape would make pieces jump.', '37': 'It becomes a clear plane.', '41': 'Join two dots to form an edge.', '50': 'group them together.', '55': 'Rebuild triangles with those IDs.', '57': 'Each tail can now move alone.', '60': 'The still cloth holds its shape.', '62': 'The line ends in frame five.', '63': 'Spend 6 ms finding the cut.', '64': 'Group the pieces in 3 ms.', '69': 'Total work stayed the same.', '77': 'Wrap it once in an outer shell', '83': 'Time the initial split', '87': 'we can draw on time', '88': 'and have the pieces ready to show.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='1dcf7edfae4036f82366d6c2cc9956fd934a8c55423930e750fabfa9d063b50c'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='98962006863d38bb0406db3c515e060ed4172938f1094c0673b8c0893d559af2'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==88 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10647/60))<.001 and a['frames']==10647 and len(a['checks'])==264
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B14',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=88,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'073';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>폴리 브리지 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='14026d339d14b3af'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B14',)}
 assert rec['reviewed']==list(range(1,89))
 assert sha(b/'pilot.json')==read(P/'trials/073.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3946 and len(game['frames'])==1598 and len(set(r['sourcePts'] for r in game['frames']))==799
 assert sha(P/'rush073.py')==game['impl']
 assert engine['shown']==9049 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/30000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from frames073 import validate
  unique=plan['gameShots'][win['window']]['cuts'][0]['pts']
  validate(unique,pts)
  assert sum(x!=y for x,y in zip(pts,pts[1:]))==len(unique)-1
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=73,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10647/60,version='v1 · 폴리 브리지와 두 갈래 천 실험',reviews=summary,holds=[],files=files,frames=10647,unityFrames=9049,unityImages=3946,gameFrames=1598,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10647,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/073.json',d);print('Local packet',sha(P/'delivery/073.json'))


def check_master():
 check_inputs()
 assert h=='aaef707e8194b9c6a4d7241c89085a7f83757bb1cbb9e07ed8b1aac16b1df6ab'
 assert sha(P/'trials/073-assembly-source-v2.json')=='773bb3e66c8fa4bd224f245f57e65a836be39e4695b2d71c94f9b140fe8c29e0'
 assert sha(P/'trials/073-reference-listening.json')=='cf91d9e423dc80251b20854b0cc699a64f70c52ecba17c61ece2f1742086ba80'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==756
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/073.json')['sha256'] and len(engine['identicalPilots'])==630
 voice=read(P/'trials/073-voice-gate.json')
 assert voice['reviewed']==list(range(1,89)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3855360
 notes=read(P/'trials/073-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B14',16)]:
  assert notes['refs']==['B14']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/073.json')['proof'])==read(P/'trials/073.json')['sha256']
 assert e.key=='14026d339d14b3af'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid073.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='eba815a783bd6e51bfc71b3578388f0b13dfe5aa4a4a0214c32f5001dcd7d50a'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10647*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==88
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1598 and len(game['previews'])==84
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==9049
  gate=a['landmarks']
  from score073 import TICKS
  from stagger073 import pose,measured_row
  assert a["replaced"]==108 and a["worstPatch"][0]<17
  from pilot073 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==76 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','pitch','flags','step','stats'))
   assert z['count']==len(list(witnesses(end))) and len(z['centres'])==z['count']
   assert z['worstLocal']<17
   assert all(abs(q*902/1080-m)<.51 for xy,uv in zip(projections(end),z['centres'],strict=True) for q,m in zip(xy,uv,strict=True))
  def point(i):return gate[str(i)]['measurement']
  assert point(5)['triangles']==56 and point(6)['triangles']==72
  assert point(10)['step']==12 and point(15)['stats'][1]==60
  assert point(19)['stats'][-1]==28 and point(22)['stats']==[4,6,3,5]
  assert point(32)['triangles']==112 and point(37)['triangles']==56
  assert point(43)['count']==3 and point(43)['step']==4
  assert all(point(i)['triangles']==72 for i in (48,53,54,57))
  assert point(50)['triangles']==90 and point(55)['stats']==[12,0,1]
  assert point(61)['stats'][0]==14 and point(66)['stats'][:7]==[14,10,10,10,16,13,15]
  assert [point(i)['stats'][-1] for i in (67,68,71)]==[28,16,17]
  assert point(79)['stats']==[34] and point(88)['step']==12
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid073 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row=measured_row(c["id"],idx,rows[idx][0])
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==9049 and a['colorSamples']==sum(counts)==83381
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==88 and audit['records'][-1]['frames'][-1]==10647
 assert audit['method']==sha(P/'mix073.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(8653, 8908)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe073.cjs' if mode=='player' else f'probe073-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'073/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('073/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-073'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
