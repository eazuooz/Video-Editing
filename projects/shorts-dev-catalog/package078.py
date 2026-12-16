"""Connect a locally verified 078 cut after three recorded comparisons. Preserve prior cuts."""
from verify078 import *
import edit078 as e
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
EN={'7': 'It’s in shadow.', '8': 'What links the two?', '13': 'Start at the eye.', '15': 'At a wall,', '16': 'each line stops.', '17': 'Join the tips.', '18': 'No view behind it.', '21': 'They go over it.', '22': 'See the cheese?', '24': 'Lines stay at eye level.', '28': 'we see the counter.', '29': 'How much can we see?', '30': 'Height matters too.', '32': 'Set up a clear pane.', '38': 'to the first hit?', '39': 'That’s its depth.', '45': 'Pick a dot from above.', '46': 'In the mouse’s view?', '47': 'Watch the yellow dot.', '48': 'Join it to the eye', '50': 'Find the cell it crosses.', '51': 'Read its number.', '52': 'The box is 3 steps away.', '53': 'The dot is 6 away.', '62': 'The box has thickness.', '64': 'Cheese comes first.', '65': 'Both read 6. It’s visible.', '67': 'see the blue dot?', '68': 'The box is still first.', '72': 'The floor dot isn’t.', '75': 'The lamp’s depth map', '78': 'a table and sofa appear.', '79': 'We modelled the view', '81': 'The first surface we hit', '82': 'tells us how far we see.', '83': 'Do it from the light', '84': 'to find the shadows.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='58308c3d8daddcde5ee58605e4d76beb93ed900c6cc0d3ba89e08a6af08d2a4c'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='ab79b3cbb2437b6eef181d07a80eec8a9a6446546eb550423f0d4801762ee479'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==84 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8303/60))<.001 and a['frames']==8303 and len(a['checks'])==252
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B20',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=84,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'078';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>프로젝트 좀보이드 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='1c8b02d5effe543e'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B20',)}
 assert rec['reviewed']==list(range(1,85))
 assert sha(b/'pilot.json')==read(P/'trials/078.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3594 and len(game['frames'])==1729 and len(set(r['sourcePts'] for r in game['frames']))==1729
 assert sha(P/'rush078.py')==game['impl']
 assert engine['shown']==6574 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from frames078 import validate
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
 d=dict(n=78,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8303/60,version='v1 · 프로젝트 좀보이드 시야와 그림자 실험',reviews=summary,holds=[],files=files,frames=8303,unityFrames=6574,unityImages=3594,gameFrames=1729,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8303,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/078.json',d);print('Local packet',sha(P/'delivery/078.json'))


def check_master():
 check_inputs()
 assert h=='9a6af26fdf99fd0707170cc6cf28c4be11b49b1ea760857aae98e06e573ef539'
 assert sha(P/'trials/078-assembly-source-v1.json')=='0238ff7bf1bd6b4c4749cf6fc97293bdcc50a9dc17a1b3ed4e0e53110cd5140d'
 assert sha(P/'trials/078-reference-listening.json')=='9cfaa8fdfc4241da9aa0047b4dc89bdce0c9a1a0f53e38fae5853e473379d13e'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==730
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/078.json')['sha256'] and len(engine['identicalPilots'])==765
 voice=read(P/'trials/078-voice-gate.json')
 assert voice['reviewed']==list(range(1,85)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2951040
 assert voice['samples']==sum(c['samples'] for c in cues)==2951040
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'snack078.py') and engine['config']['route']==sha(P/'sight078.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/078-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B20',13)]:
  assert notes['refs']==['B20']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/078.json')['proof'])==read(P/'trials/078.json')['sha256']
 assert e.key=='1c8b02d5effe543e'
 assert read(qa/'encoded.json')['depthShader']==sha(P/'Depth078.shader.txt')==rec['depthShader']
 assert read(qa/'levels.json')['aac']==sha(media/'master.m4a')
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid078.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='78b5f697df545dc70db7575d4c41831a5ce113a40e55186f121d45b4567e6802'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8303*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==84
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1729 and len(game['previews'])==91
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==6574
  gate=a['landmarks']
  from score078 import TICKS,pose
  from pilot078 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==72 and set(map(int,gate))==set(TICKS)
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
  assert data(5)==data(7)==data(55)
  assert data(55)[2:4]==[3.,0] and data(55)[-1]==3
  assert data(60)[0]==2.05 and 3<data(60)[2]<3.25 and data(60)[3]==0
  assert data(65)[2:4]==[6.,1] and data(65)[6]==0
  assert data(68)==data(70) and data(74)[6]==1
  assert data(74)==data(84)
  assert engine['depth']['heights']==list(range(160,311)) and engine['depth']['targetChecks']==302
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid078 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==6574 and a['colorSamples']==sum(counts)==19076
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==84 and audit['records'][-1]['frames'][-1]==8303
 assert audit['method']==sha(P/'mix078.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==13 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7370, 7685)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe078.cjs' if mode=='player' else f'probe078-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'078/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('078/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-078'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
