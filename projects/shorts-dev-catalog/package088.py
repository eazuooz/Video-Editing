"""Connect a locally verified 088 cut after three recorded comparisons. Preserve prior cuts."""
from verify088 import *
import edit088 as e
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
EN={'1': 'How do you open a door on the run?', '2': 'Why is opening a single door', '3': 'so tricky in a game?', '4': 'We built this red door.', '6': 'A bit too far back.', '7': "I still can't reach.", '8': 'Hand to knob?', '9': 'Eleven centimetres apart.', '10': 'What if I move right up?', '11': 'My hand reaches,', '12': 'but it clips through me.', '13': 'Step back a bit.', '14': 'No overlap. Still in reach.', '16': 'The hand stays put?', '17': 'The knob sits near the edge', '18': 'and traces an arc.', '19': 'Stretch farther?', '20': "Now it's out of reach.", '21': 'I have to move with it', '22': 'and make room to pass.', '25': "and we'd grab thin air.", '26': 'How can we align it?', '28': 'Press Open.', '30': 'then we reach for the knob.', '31': 'Where does that left hand land?', '32': 'We set our feet too,', '33': 'then play a preset action.', '34': 'Push the door, let go,', '35': 'and walk through.', '36': 'What if, on contact,', '37': 'I try to step back?', '38': 'Until the move ends,', '39': 'movement is locked.', '40': 'The hand fits,', '41': "but I can't turn right away.", '42': 'Still running with a hand on the rail?', '43': "Let's keep the walk.", '44': 'Keep the legs walking.', '45': 'Layer the arm motion on top.', '47': 'Target the knob.', '49': 'Set the hand target first,', '50': 'then bend the joints to fit.', '51': 'Inverse kinematics.', '53': 'the elbow straightens more.', '56': 'Now press a button.', '57': 'The door opens first.', '58': 'Coming the other way,', '59': 'same swing?', '61': 'Which side am I on?', '62': 'Swing away from me.', '63': "But if someone's over there,", '64': 'check that side too.', '65': "This pipe doesn't move, right?", '66': 'What if we fix just one edge of a door?', '67': 'Pivot on a hinge', '68': 'and limit the angle.', '69': 'No Open button now.', '70': 'Push it with your body.', '71': 'As you push against it,', '74': 'it keeps swinging.', '75': "Let's make it slow down sooner.", '76': 'Same speed on approach,', '77': 'yet a smaller gap.', '79': 'For a close-up of the hand,', '80': 'line it up with the knob.', '81': 'To keep a run fluid,', '82': 'let the runner go straight through.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='fef258c7e73e2d8729d69bdde392ac7406977a2a125f4dab73f1fc53db818ac6'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='3bd35ae6da2d5dc30515ee7fbe483d05c40902bfe8cb2c6781bd0f486d0afb4a'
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
  assert abs(a['duration']-(8215/60))<.001 and a['frames']==8215 and len(a['checks'])==246
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B31',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'FreePlay India' in t and 'Mirror’s Edge Catalyst' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # English corrections were authored and applied before fixing the game timestamp check.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=82,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'088';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>미러스 엣지 카탈리스트 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='cb785256418526fd'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B31',)}
 assert rec['reviewed']==list(range(1,83))
 assert sha(b/'pilot.json')==read(P/'trials/088.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2747 and len(game['frames'])==984 and len(set(r['sourcePts'] for r in game['frames']))==984
 assert sha(P/'rush088.py')==game['impl']
 assert engine['shown']==7231 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing088 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing088 import validate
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
 d=dict(n=88,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8215/60,version='v1 · 미러스 엣지 카탈리스트 · 문을 여는 네 가지 방법',reviews=summary,holds=[],files=files,frames=8215,unityFrames=7231,unityImages=2747,gameFrames=984,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8215,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/088.json',d);print('Local packet',sha(P/'delivery/088.json'))


def check_master():
 check_inputs()
 assert h=='bd3f62bc60688e89436073e3e9ce6271564b5647358702ca2fa994c97bc1df40'
 assert sha(P/'trials/088-assembly-source-v1.json')=='8570e69c05661ecc814a608843370e7c77b686e6a4fdb692c66a648c45f7e330'
 assert sha(P/'trials/088-reference-listening.json')=='65a612d4a00b3d68e311fcf516d753c39c194069f5be411136322a8569f9f072'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==767
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/088.json')['sha256'] and len(engine['identicalPilots'])==380
 voice=read(P/'trials/088-voice-gate.json')
 assert voice['reviewed']==list(range(1,83)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2926080
 assert voice['samples']==sum(c['samples'] for c in cues)==2926080
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'swing088.py') and engine['config']['route']==sha(P/'hingemesh088.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/088-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B31',15)]:
  assert notes['refs']==['B31']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/088.json')['proof'])==read(P/'trials/088.json')['sha256']
 assert e.key=='cb785256418526fd'
 assert read(qa/'encoded.json')['simulation']==sha(P/'swing088.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid088.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='9dc82a643be3009ccfdbd36f36dae8266341c1b8bcbec79f152f9935386ac9ec'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8215*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==82
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==984 and len(game['previews'])==64
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7231
  gate=a['landmarks']
  from score088 import TICKS,pose
  from verify088 import centres_of
  from grid088 import trace
  rows=trace(engine['folder'])
  assert len(gate)==len(a['projectedPixels'])==76 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','step','stick','applied'))
   assert z['clearance']==end['actor']['free'] and z['reachError']==end['actor']['error']
   assert z['swing']==end['actor']['angle'] and z['paired']==end['second']['angle']
   assert z['other']==end['opposite'] and z['contact']==end['actor'].get('impulse',0)
   assert z['worstLocal']<13 and a['worstPatch'][0]<13 and a['directLuma'][0]<10
   idx=cues[i-1]['views'][-1][2]
   assert z['count']==len(z['centres'])==6 and z['centres']==centres_of(rows[idx],end,idx).tolist()
  def point(i):return gate[str(i)]['measurement']
  assert .108<point(9)['reachError']<.110
  assert point(12)['clearance']<0<point(14)['clearance']
  assert point(14)['reachError']<.001<point(16)['reachError']<point(20)['reachError']
  assert point(30)['reachError']<.001 and point(35)['swing']>1.5
  assert point(37)['stick']==point(39)['stick']==-1 and point(37)['applied']==point(39)['applied']==0
  assert point(41)['applied']==-1
  assert point(51)['reachError']<.001 and point(53)['reachError']<.001<point(54)['reachError']
  assert point(60)['clearance']<0<point(62)['clearance'] and point(62)['swing']<0<point(60)['swing']
  assert point(63)['other']>0>point(64)['other']
  assert point(68)['swing']>1.65 and point(70)['contact']>0
  assert point(74)['swing']>point(73)['swing'] and point(74)['contact']==point(73)['contact']==0
  assert point(77)['swing']>point(77)['paired']+.28
  assert a['motionFrames']==sum(a['sideFrames'].values())
  counts=[]
  for c in cues:
   for _,_,idx in c.get('views',[]):
    pair=rows[idx]
    assert len(pair)==2 and all(int(row['id'])==c['id'] for row in pair)
    rowstate=pose(c['id'],int(pair[0]['tick']))
    counts.append(len(centres_of(pair,rowstate,idx)))
  assert len(counts)==7231 and a['colorSamples']==sum(counts)==43386
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==82 and audit['records'][-1]['frames'][-1]==8215
 assert audit['method']==sha(P/'mix088.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==15 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7658, 7813)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe088.cjs' if mode=='player' else f'probe088-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'088/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('088/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-088'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
