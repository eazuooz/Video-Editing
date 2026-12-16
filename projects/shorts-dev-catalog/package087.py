"""Connect a locally verified 087 cut after three recorded comparisons. Preserve prior cuts."""
from verify087 import *
import edit087 as e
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
EN={'1': 'See me through the gap?', '2': 'Do I see you too?', '6': 'Watch both white dots.', '9': 'What does Yellow see?', '10': 'No white dot yet.', '12': 'Join the dots overhead.', '13': 'Just one line.', '14': 'At the same positions,', '15': 'both see at once.', '17': 'screens can differ in time.', '19': 'Blue moves right away.', '20': 'Yellow waits for an update.', '21': 'Blue sees Yellow at tick 0.', '23': 'We use 60 frames per second.', '24': 'Blue sends an input.', '25': 'Two ticks to the server.', '26': 'From there to Yellow?', '27': 'Three more ticks.', '29': 'wait one more tick.', '33': 'Is it the same for everyone?', '34': 'Ping is the time to a server', '35': 'and back.', '36': 'Assume equal travel times.', '37': 'Change only Yellow’s ping.', '38': 'Two ticks round trip?', '39': 'One tick back.', '40': 'Yellow sees Blue after four.', '42': 'Now it takes nine frames.', '45': 'that’s peeker’s advantage.', '47': 'Back to six frames.', '51': 'Look at Yellow’s view.', '53': 'Take a photo at tick 16.', '54': 'Six ticks behind,', '55': 'it shows Blue at tick 10.', '58': 'takes three ticks to reach the server.', '59': 'It arrives at tick 19.', '60': 'Blue is already out of sight.', '63': 'Blue at tick 10.', '64': 'Two ticks to reach the server.', '65': 'The server logged it at 12.', '66': 'Seven ticks before 19.', '67': 'Check that record.', '68': 'A white dot!', '71': 'is a kind of lag compensation.', '74': 'Subtract five from 19.', '75': 'The oldest record is tick 14.', '76': 'Blue is hidden by then.', '77': 'No point this time.', '79': 'Two ticks round trip?', '80': 'Add one to display. Three ticks.', '81': 'Below the cap of five.', '82': 'Allow seven ticks,', '83': 'and Yellow scores too.', '84': 'Blue saw Yellow first,', '85': 'but gets caught after hiding.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='6d53828bc47d548991ce44df0dcd60061a690af0023aa2e99b1e866991fd7766'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='f327da7865f4f2469c93c72f49344978dbd7ce24e0bda0a1ba25a3a483ace40d'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==85 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8513/60))<.001 and a['frames']==8513 and len(a['checks'])==255
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B29',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'Copyright Free Gameplays' in t and 'Fall Guys' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # English corrections were authored and applied before fixing the game timestamp check.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=85,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'087';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>폴가이즈 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='f4206c02e9dc6df6'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B29',)}
 assert rec['reviewed']==list(range(1,86))
 assert sha(b/'pilot.json')==read(P/'trials/087.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3187 and len(game['frames'])==984 and len(set(r['sourcePts'] for r in game['frames']))==984
 assert sha(P/'rush087.py')==game['impl']
 assert engine['shown']==7529 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing087 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing087 import validate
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
 d=dict(n=87,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8513/60,version='v1 · 폴가이즈 · 두 화면과 사진 한 장',reviews=summary,holds=[],files=files,frames=8513,unityFrames=7529,unityImages=3187,gameFrames=984,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8513,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/087.json',d);print('Local packet',sha(P/'delivery/087.json'))


def check_master():
 check_inputs()
 assert h=='a0a61eb463bbce952182346a2caedf2cfae7a2b3bff2866d406a709388aac16e'
 assert sha(P/'trials/087-assembly-source-v1.json')=='7728c1ac09921a0220249c2ef300ba36c2c4f3f342ae3645b61d929e792a492b'
 assert sha(P/'trials/087-reference-listening.json')=='104e12206bd5e3bef8e69a80aa7e537801c53de356aded1a533bf672e5c3ee97'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==791
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/087.json')['sha256'] and len(engine['identicalPilots'])==395
 voice=read(P/'trials/087-voice-gate.json')
 assert voice['reviewed']==list(range(1,86)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3068160
 assert voice['samples']==sum(c['samples'] for c in cues)==3068160
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'corner087.py') and engine['config']['route']==sha(P/'snackmesh078.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/087-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B29',16)]:
  assert notes['refs']==['B29']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/087.json')['proof'])==read(P/'trials/087.json')['sha256']
 assert e.key=='f4206c02e9dc6df6'
 assert read(qa/'encoded.json')['simulation']==sha(P/'corner087.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid087.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='c341adb0a29040b785356308b9672d13aaabefebddb68eb1f85c57a5d3631cb8'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8513*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==85
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==984 and len(game['previews'])==51
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7529
  gate=a['landmarks']
  from score087 import TICKS,pose
  from score087 import projections
  assert len(gate)==len(a['projectedPixels'])==79 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','step','a','b','visibleA','visibleB','record','age','limit'))
   assert z['count']==(4 if end['view'] in (*range(1,9),*range(19,25),37) else 2) and len(z['centres'])==z['count']
   assert z['worstLocal']<13 and a['worstPatch'][0]<13 and a['directLuma'][0]<10
   assert z['count']>=2
   assert all(abs(q*902/1080-m)<.51 for xy,uv in zip(list(projections(end))[:z["count"]],z['centres'],strict=True) for q,m in zip(xy,uv,strict=True))
  def point(i):return gate[str(i)]['measurement']
  def eyes(i):
   m=point(i)
   return m['step'],m['visibleA'],m['visibleB']
  assert eyes(7)==(0,True,False) and eyes(15)==(3,True,True)
  assert eyes(27)==(5,True,False) and eyes(29)==(6,True,True)
  assert eyes(39)==(3,True,False) and eyes(40)==(4,True,True) and eyes(42)==(9,True,True)
  assert eyes(50)==(12,False,True) and eyes(55)==(16,False,True) and point(55)['b']==10
  assert eyes(60)==(19,False,True) and point(60)['a']==17
  assert point(66)['record']==12 and eyes(69)==(19,True,True)
  assert point(75)['record']==14 and eyes(77)==(19,False,True)
  assert point(81)['age']==3 and point(81)['limit']==5 and eyes(81)==(15,True,True)
  assert point(83)['limit']==7 and point(83)['age']==7 and eyes(85)==(16,False,True)
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid087 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(4 if rowstate['view'] in (*range(1,9),*range(19,25),37) else 2)
  assert len(counts)==7529 and a['colorSamples']==sum(counts)==20956
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==85 and audit['records'][-1]['frames'][-1]==8513
 assert audit['method']==sha(P/'mix087.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7681, 7836)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe087.cjs' if mode=='player' else f'probe087-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'087/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('087/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-087'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
