"""Connect a locally verified 076 cut after three recorded comparisons. Preserve prior cuts."""
from verify076 import *
import edit076 as e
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
EN={'8': 'Check the other ducks.', '9': 'Each makes 17 checks.', '23': 'Only two get spots.', '24': 'They plan their paths.', '26': '1 per step so far.', '30': 'And the rest?', '36': 'Goal cell = 0.', '43': 'Eight steps straight.', '50': 'Same arrow, too.', '60': 'Face the mean direction.', '62': 'Edge toward the centre.', '64': 'That’s Boids.', '70': 'In the zombie demo,', '71': '90 curves were drawn first.', '72': 'Here, just three.', '80': 'Two to the bridge.', '86': 'It plans its own path.', '88': 'It arrives, wings out.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='d5db52c3bfc993bd81615222776194296652ec4fa6b16609a8fd3e544ee36cce'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='103e3d7c2c67cd45d3302919b0ece6483e0d33d681ace6c70f174691a32386ef'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==92 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10170/60))<.001 and a['frames']==10170 and len(a['checks'])==276
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B17',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=92,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'076';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>휴머니티 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='cfd47b35b54d133b'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B17',)}
 assert rec['reviewed']==list(range(1,93))
 assert sha(b/'pilot.json')==read(P/'trials/076.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3980 and len(game['frames'])==1786 and len(set(r['sourcePts'] for r in game['frames']))==1786
 assert sha(P/'rush076.py')==game['impl']
 assert engine['shown']==8384 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from frames076 import validate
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
 d=dict(n=76,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10170/60,version='v1 · 휴머니티와 연못에서 본 무리의 길 찾기',reviews=summary,holds=[],files=files,frames=10170,unityFrames=8384,unityImages=3980,gameFrames=1786,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10170,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/076.json',d);print('Local packet',sha(P/'delivery/076.json'))


def check_master():
 check_inputs()
 assert h=='c1f5c7dcfdf203cbdcbc0ff91c7538d880376261fbeacf347551c309841cd4e5'
 assert sha(P/'trials/076-assembly-source-v1.json')=='0606efd9f70e5cefb256fb988025cfb73fcfdd2d1c0deb7002d9c73132f8ab3d'
 assert sha(P/'trials/076-reference-listening.json')=='3df75ba5df37609efa831bd9f14ffc3aa53589d2ae0fbf891b326d7fb76dc112'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==807
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/076.json')['sha256'] and len(engine['identicalPilots'])==686
 voice=read(P/'trials/076-voice-gate.json')
 assert voice['reviewed']==list(range(1,93)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3669120
 assert voice['samples']==sum(c['samples'] for c in cues)==3669120
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'flock076.py') and engine['config']['route']==sha(P/'pond076.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/076-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B17',18)]:
  assert notes['refs']==['B17']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/076.json')['proof'])==read(P/'trials/076.json')['sha256']
 assert e.key=='cfd47b35b54d133b'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid076.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='12f39284b19bcdeb7b444f4c5999a94790f78c7a6cf1ce9690d0f6429a0e7ed5'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10170*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==92
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1786 and len(game['previews'])==92
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==8384
  gate=a['landmarks']
  from score076 import TICKS,pose
  from pilot076 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==80 and set(map(int,gate))==set(TICKS)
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
  assert data(10)[-1]==306 and data(15)==[5000,200,5,5]
  assert data(23)==[3,2,2] and data(28)==[3,3,5,5]
  assert data(39)==[16,73] and data(40)==[72,72]
  assert data(43)==[8,8.,4.,8.] and data(44)[2:]==[4.,3.]
  assert data(46)==[12,12.,4.,8.]
  assert data(49)==data(51)==[.44] and data(55)[0]==3
  assert data(58)[1]<0 and data(66)[-2]<0<data(66)[-1]
  assert data(75)[1]==18 and data(78)[1]<4
  assert data(79)==[10,4,6] and data(80)==data(82)==[0,0,4,6]
  assert data(85)==[1,0,4,6] and data(86)==[1,6,4,6]
  assert data(87)==data(92)==[1,6,3.,8.]
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid076 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==8384 and a['colorSamples']==sum(counts)==54684
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==92 and audit['records'][-1]['frames'][-1]==10170
 assert audit['method']==sha(P/'mix076.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==18 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(8965, 9282)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe076.cjs' if mode=='player' else f'probe076-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'076/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('076/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-076'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
