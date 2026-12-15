"""Connect a locally verified 077 cut after three recorded comparisons. Preserve prior cuts."""
from verify077 import *
import edit077 as e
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
EN={'5': 'Tips still sway.', '9': 'Rendering single hairs', '10': 'is strand rendering.', '17': 'Leave point one in midair.', '18': 'Only the neck turns.', '19': 'The root floats.', '24': 'Store the root’s weights.', '30': 'A computer places them.', '32': 'Point all hairs out.', '36': 'Hair grows at angles.', '37': 'Down on the body,', '38': 'along a bone on the leg.', '41': 'Too tidy?', '42': 'Keep roots fixed.', '44': 'Small locks form.', '56': 'Pin just the root.', '59': 'reset each span’s length.', '63': 'Past the fence by the water,', '64': 'render the path and waves too.', '67': 'They’re guides.', '70': 'find a guide on the same side.', '71': 'Take that guide’s motion.', '72': 'Add it to each strand.', '74': 'We simulate fewer of them.', '75': 'Drawing isn’t 10× faster.', '78': 'Set HairWorks to All.', '84': 'each frame gets 16.7 ms.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='5ac646164eb85dcbedc9df4bf16ee56a1d4123fa112412acfd3691fe63cd071e'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='9076b14bfd49335496f3acaca84abebd0ea2771ba9a41932e7f74371636b6ac2'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==89 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(9677/60))<.001 and a['frames']==9677 and len(a['checks'])==267
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B18',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=89,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'077';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>위쳐 3 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='aed931f256d11dc6'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B18',)}
 assert rec['reviewed']==list(range(1,90))
 assert sha(b/'pilot.json')==read(P/'trials/077.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3677 and len(game['frames'])==1703 and len(set(r['sourcePts'] for r in game['frames']))==1703
 assert sha(P/'rush077.py')==game['impl']
 assert engine['shown']==7974 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from frames077 import validate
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
 d=dict(n=77,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=9677/60,version='v1 · 위쳐 3 말갈기와 열 가닥의 물리 실험',reviews=summary,holds=[],files=files,frames=9677,unityFrames=7974,unityImages=3677,gameFrames=1703,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=9677,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/077.json',d);print('Local packet',sha(P/'delivery/077.json'))


def check_master():
 check_inputs()
 assert h=='5d43ca4c86cce3e06d1a2f6c359f98d950c69e40779e3c12bae9259abafb6614'
 assert sha(P/'trials/077-assembly-source-v2.json')=='27abef92edaca4969408cf0cb470f076dc5e34c1e2b83a3abe207151b1ba30f6'
 assert sha(P/'trials/077-reference-listening.json')=='0dfe11095e773996f1b4f5daf274027e34bcf2299bfd64bd5597c02da0ac1921'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==767
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/077.json')['sha256'] and len(engine['identicalPilots'])==625
 voice=read(P/'trials/077-voice-gate.json')
 assert voice['reviewed']==list(range(1,90)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3590400
 assert voice['samples']==sum(c['samples'] for c in cues)==3590400
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'mane077.py') and engine['config']['route']==sha(P/'neck077.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/077-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B18',16)]:
  assert notes['refs']==['B18']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/077.json')['proof'])==read(P/'trials/077.json')['sha256']
 assert e.key=='aed931f256d11dc6'
 assert read(qa/'encoded.json')['legend']==sha(P/'legend077.py')==rec['legend']
 assert rec['reuseLevels']==sha(qa/'levels.json')
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid077.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='e2e048620e0cd421ff94817a98a2369aaa47d9db10f6a9977c4aa05d9e5a9021'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==9677*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==89
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1703 and len(game['previews'])==87
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7974
  gate=a['landmarks']
  from score077 import TICKS,pose
  from pilot077 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==77 and set(map(int,gate))==set(TICKS)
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
  assert data(6)==data(89) and data(6)[:2]==[100,10]
  assert data(12)[:2]==[7,6] and data(13)[2]>data(12)[2]
  assert data(19)[0]>.2 and data(22)==[14,28]
  assert abs(sum(data(25)[1:4])-1)<1e-6 and data(30)[1]==100
  assert data(33)==[100,6] and data(40)[1]>data(44)[1]>0
  assert data(50)[:2]==[53,47]
  assert data(55)[0]==data(57)[0]==75 and data(55)[1:]!=data(57)[4:]
  assert data(58)[1]>1.02 and data(59)==[0,1]
  assert data(61)==[100,600] and data(68)==[10,60]
  assert data(72)[:2]==[40,44] and data(72)[2]==data(72)[3]>0
  assert data(75)==[100,10,600,60]
  assert data(82)==[56,560000] and data(83)==[60]
  assert abs(data(84)[0]-1000/60)<1e-6 and data(86)[1:]==[3.8,.228]
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid077 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==7974 and a['colorSamples']==sum(counts)==30456
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==89 and audit['records'][-1]['frames'][-1]==9677
 assert audit['method']==sha(P/'mix077.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7879, 8170)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe077.cjs' if mode=='player' else f'probe077-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'077/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('077/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-077'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
