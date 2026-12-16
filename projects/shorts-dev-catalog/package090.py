"""Connect a locally verified 090 cut after three recorded comparisons. Preserve prior cuts."""
from verify090 import *
import edit090 as e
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
EN={'2': 'We made a field like this.', '3': 'Something looked off.', '6': "Let's clear the grass", '7': 'and try 3 paper leaves.', '21': 'At each leaf,', '24': 'and leaves move in cover.', '31': 'Shuffle the start times?', '33': 'Start on the left.', '34': 'Delay each next stalk.', '37': 'The last lags by a second.', '43': 'Its radius is 5 m.', '46': 'are equally far away.', '47': 'Both are inside the circle,', '48': 'so both move.', '49': 'But in front of blue?', '51': 'We checked distance', '52': 'and missed the wall.', '55': 'Only yellow shows.', '58': 'past both wall ends.', '61': 'Even inside,', '62': 'turn wind off in the shadow.', '66': 'It only blocks the wind.', '75': 'Save an arrow at each grid point.', '80': 'Back to our first wall.', '81': 'Above, it blocks the wind.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='2ce35ba29084c548e0e496e7064873b0c4013cd65f112e50fe672791eac13307'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='5bf9583ab8ff9d17fc764b834a1dc5f2f6e27c1e681d42c18051dd5c1dac63c9'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==82 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8285/60))<.001 and a['frames']==8285 and len(a['checks'])==246
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B33',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'THE RESPAWN ZONE' in t and 'The Witcher 3' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # Keep source times for every English correction.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=82,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'090';folder.mkdir(exist_ok=True)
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
 assert key=='0c7350872c2e4d00'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B33',)}
 assert rec['reviewed']==list(range(1,83))
 assert sha(b/'pilot.json')==read(P/'trials/090.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3292 and len(game['frames'])==984 and len(set(r['sourcePts'] for r in game['frames']))==984
 assert sha(P/'wheat090.py')==game['impl']
 assert engine['shown']==7301 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing090 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing090 import validate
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
 d=dict(n=90,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8285/60,version='v1 · 위쳐 3 · 밀밭의 바람과 벽 뒤의 잎',reviews=summary,holds=[],files=files,frames=8285,unityFrames=7301,unityImages=3292,gameFrames=984,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8285,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/090.json',d);print('Local packet',sha(P/'delivery/090.json'))


def check_master():
 check_inputs()
 assert h=='2134d09ea0eeef1523ca7a31f1d093d0ac46b6e86f26808917c104c8176e0add'
 assert sha(P/'trials/090-assembly-source-v1.json')=='ebccd7ae0b7036b0813c35dc1764ed47a7be144c45b7ef1b2c4b2244c244a95a'
 assert sha(P/'trials/090-reference-listening.json')=='5e05cc646d913ca0d3d17cd7ade4ff8863bcb795b99741ccd523b49a04a98907'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==772
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/090.json')['sha256'] and len(engine['identicalPilots'])==380
 voice=read(P/'trials/090-voice-gate.json')
 assert voice['reviewed']==list(range(1,83)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3031680
 assert voice['samples']==sum(c['samples'] for c in cues)==3031680
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'wind090.py') and engine['config']['route']==sha(P/'farm090.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/090-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B33',16)]:
  assert notes['refs']==['B33']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/090.json')['proof'])==read(P/'trials/090.json')['sha256']
 assert e.key=='0c7350872c2e4d00'
 assert read(qa/'encoded.json')['simulation']==sha(P/'wind090.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid090.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='3017cb35b5bbd1d03046d5d7b14767a86bf95c6e27e92e9a89bbb22344781035'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8285*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==82
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==984 and len(game['previews'])==61
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7301
  gate=a['landmarks']
  from score090 import TICKS,pose
  from verify090 import centres_of
  from grid090 import trace
  rows=trace(engine['folder'])
  assert len(gate)==len(a['projectedPixels'])==76 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==val for k,val in report_state(end).items())
   assert z['worstLocal']<13 and a['worstPatch'][0]<13 and a['directLuma'][0]<10
   idx=cues[i-1]['views'][-1][2]
   assert z['count']==len(z['centres'])==6 and z['centres']==centres_of(rows[idx],end,idx).tolist()
  def point(i):return gate[str(i)]['measurement']
  assert point(12)['wall']==1 and point(12)['bpush']==point(12)['ypush']>0
  assert point(48)['wall']==0 and point(52)['wall']==1
  assert point(48)['bpush']==point(52)['bpush']==point(52)['ypush']>0
  assert point(63)['bpush']==point(64)['bpush']==0
  assert point(64)['ypush']>point(63)['ypush']>0
  assert point(67)['flow'][0]<0<point(68)['flow'][0]<point(71)['flow'][0]
  assert point(68)['flow'][1]>point(70)['flow'][1]>0
  assert point(78)['step']==106 and point(79)['wallZ']==1.9
  assert point(82)['flow']==point(71)['flow'] and point(82)['bpush']==0<point(82)['ypush']
  assert a['motionFrames']==sum(a['sideFrames'].values())
  counts=[]
  for c in cues:
   for _,_,idx in c.get('views',[]):
    pair=rows[idx]
    assert len(pair)==2 and all(int(row['id'])==c['id'] for row in pair)
    rowstate=pose(c['id'],int(pair[0]['tick']))
    counts.append(len(centres_of(pair,rowstate,idx)))
  assert len(counts)==7301 and a['colorSamples']==sum(counts)==43806
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==82 and audit['records'][-1]['frames'][-1]==8285
 assert audit['method']==sha(P/'mix090.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7051, 7206)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe090.cjs' if mode=='player' else f'probe090-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'090/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('090/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-090'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
