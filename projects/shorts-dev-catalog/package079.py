"""Connect a locally verified 079 cut after three recorded comparisons. Preserve prior cuts."""
from verify079 import *
import edit079 as e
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
EN={'5': 'Save its positions.', '6': 'Is that faster than math?', '7': 'Even a lookup', '12': 'From above,', '13': 'mark the bar’s tip.', '14': 'As it moves,', '15': 'track only x.', '16': 'Move the paper too.', '17': 'It slows to the right', '18': 'and speeds up midway.', '19': 'How do we get x?', '22': 'Save x at each start.', '23': 'In this slot,', '26': 'Second, calculate x.', '27': 'Use the angle’s sine.', '28': 'Go clockwise from the top.', '29': 'Sine gives x on this ring.', '34': 'Flip it to finish.', '35': 'Align the three rows.', '37': 'Turn a bit.', '41': 'And the table?', '44': 'The table holds x.', '52': 'vary their angles.', '53': 'For all three tests,', '54': 'keep those angles fixed.', '58': 'We only find x.', '61': 'Table on desk?', '62': 'Read it now.', '63': 'On a shelf?', '64': 'Go and get it.', '65': 'Computers keep handy data', '66': 'close by too.', '71': 'One per strip.', '72': 'Mix up the read order.', '73': 'Run 31 trials.', '76': '1/1,000,000 second', '77': 'is one microsecond.', '82': 'Still fastest.', '83': 'In their test,', '88': 'Faster game?', '89': 'At 60 fps,', '90': 'each frame gets about 17,000 µs.', '91': 'Sine used about 55.', '92': 'That’s under 1%.', '96': 'How much error is OK here?', '99': 'At worst, versus sine,', '100': 'table error: under 1 px.', '101': 'Parabola: nearly 7 px.', '106': 'Fastest', '107': 'and within a pixel.', '110': 'Error and speed.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='8e6db09238a2e1fc66941239b408af4b287b08cf1782bcac19b36df600cdfbe8'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='648b8e928c4fdd0b296541121c22e27622e133e77ccbd9255ed28ea3f3f540fd'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==111 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10399/60))<.001 and a['frames']==10399 and len(a['checks'])==333
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B21',))
  assert t.count('Gameplay - https://www.youtube.com/@copyrightfreegameplays')==1
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=111,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'079';folder.mkdir(exist_ok=True)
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
 assert key=='0afcb16c3eba47b4'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B21',)}
 assert rec['reviewed']==list(range(1,112))
 assert sha(b/'pilot.json')==read(P/'trials/079.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==4371 and len(game['frames'])==1616 and len(set(r['sourcePts'] for r in game['frames']))==1616
 assert sha(P/'rush079.py')==game['impl']
 assert engine['shown']==8783 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from frames079 import validate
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
 d=dict(n=79,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10399/60,version='v1 · 폴가이즈 색종이 2,475장 · 속도와 오차 비교',reviews=summary,holds=[],files=files,frames=10399,unityFrames=8783,unityImages=4371,gameFrames=1616,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10399,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/079.json',d);print('Local packet',sha(P/'delivery/079.json'))


def check_master():
 check_inputs()
 assert h=='806bba321f583b3515ea80e6e4994a10b0c8ae42b01177a43aa6edc5a03e65ca'
 assert sha(P/'trials/079-assembly-source-v1.json')=='e7275ee191acfc4e116aac52d700079ece7ec4a2ed9b1325895f9ff4557295ab'
 assert sha(P/'trials/079-reference-listening.json')=='fe0cdfa49fba619ca98203bc081a97eaa28cbfbbb1bd6357d4d64c3d5ec7f1b3'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==1006
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/079.json')['sha256'] and len(engine['identicalPilots'])==495
 voice=read(P/'trials/079-voice-gate.json')
 assert voice['reviewed']==list(range(1,112)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3734400
 assert voice['samples']==sum(c['samples'] for c in cues)==3734400
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'paper079.py') and engine['config']['route']==sha(P/'snackmesh078.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/079-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B21',19)]:
  assert notes['refs']==['B21']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/079.json')['proof'])==read(P/'trials/079.json')['sha256']
 assert e.key=='0afcb16c3eba47b4'
 assert read(qa/'encoded.json')['simulation']==sha(P/'paper079.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid079.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='939163aff9580868d7057e0fd783d85dbfb17e72361e52ac9bff58f4fe5ce1a6'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10399*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==111
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1616 and len(game['previews'])==91
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==8783
  gate=a['landmarks']
  from score079 import TICKS,pose
  from pilot079 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==99 and set(map(int,gate))==set(TICKS)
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
  def data(i):return point(i)['stats']
  assert data(21)==[1024]
  measured=read(P/'trials/079-measure.json')
  assert sha(P/'trials/079-measure.json')=='1fae72c8544b0f589b89b95221c19e934c897be436a46765eddf706708d124bb'
  assert sha(b/measured['measurementPath'])==measured['measurement']
  med={(r['spread'],r['method']):r['medianUs'] for r in measured['durations']}
  for spread,idx in [(False,79),(True,81)]:
   vals=data(idx)
   assert vals==[med[spread,m] for m in ('table','approx','sin')]
   assert 0<vals[0]<vals[1]<vals[2]
  assert data(75)==data(79)[:1] and data(78)==data(79)
  assert abs(data(92)[0]-data(81)[2]*60/1e6)<1e-9
  assert data(99)==data(100)==data(101)
  assert .733<data(99)[2]<.734 and 6.72<data(99)[5]<6.73
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid079 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==8783 and a['colorSamples']==sum(counts)==28560
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==111 and audit['records'][-1]['frames'][-1]==10399
 assert audit['method']==sha(P/'mix079.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==19 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(9432, 9708)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe079.cjs' if mode=='player' else f'probe079-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'079/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('079/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-079'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
