"""Connect a locally verified 092 cut after three recorded comparisons. Preserve prior cuts."""
from verify092 import *
import edit092 as e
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
EN={'3': 'If you loop a picture of fire,', '4': 'it burns behind the ball.', '10': 'Instead of drawing each flame,', '11': "let's move the surrounding air.", '12': 'Box in the area to simulate.', '15': 'Divide in depth too.', '20': 'Show air speed and direction', '21': 'with an arrow.', '22': 'Track smoke separately.', '24': 'Burn fuel to make heat and smoke.', '27': 'Heat moves along the arrows.', '30': "isn't much like fire.", '31': 'Add swirls to the flow.', '33': 'See that bright center?', '34': 'Keep only hot cells.', '35': 'The code that adds color', '36': 'is called a shader.', '39': 'See the flame now?', '40': 'Roll the same ball slowly.', '43': 'Heat drops in that cell.', '44': 'When heat rises from below,', '49': 'Fire spreads underneath.', '51': 'What if we tilt the meat?', '52': 'Fire hits the low end first', '53': 'so the two heights differ.', '54': 'Shape alone changes the flame.', '56': 'What if only the flames move?', '57': 'Look, the stones never dim.', '61': 'place a small light.', '62': 'Total weight sets its brightness.', '64': 'Fire and light shift right.', '67': 'we have about 17 ms per frame.', '68': "In the original video's test,", '69': 'fire alone took about 2.4 ms.', '74': 'See the stones light up?'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='7cef130805ab65be7a4003bb27f71c3e4650328b58001c63863166a5d5a0b565'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='b849fcc0ec1c5f5a60ed8f82782ee65a1ec88a43f15ac6a8757eef4e7e529204'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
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
  assert abs(a['duration']-(8201/60))<.001 and a['frames']==8201 and len(a['checks'])==222
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B36',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'Gabriel Faro' in t and 'Valheim' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # English corrections were authored and applied before fixing the game timestamp check.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=74,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'092';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>발헤임 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='d10baa60797bc4c6'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B36',)}
 assert rec['reviewed']==list(range(1,75))
 assert sha(b/'pilot.json')==read(P/'trials/092.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2788 and len(game['frames'])==894 and len(set(r['sourcePts'] for r in game['frames']))==894
 assert sha(P/'rush092.py')==game['impl']
 assert engine['shown']==7307 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing089 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing089 import validate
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
 d=dict(n=92,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8201/60,version='v1 · 발헤임 · 모닥불을 가르는 공과 불빛',reviews=summary,holds=[],files=files,frames=8201,unityFrames=7307,unityImages=2788,gameFrames=894,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8201,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/092.json',d);print('Local packet',sha(P/'delivery/092.json'))


def check_master():
 check_inputs()
 assert h=='9eba3573e865d3a7201bd4244b5f2c6773e26b1a16bf66f3b1134f716d427f6b'
 assert sha(P/'trials/092-assembly-source-v2.json')=='3b39084537e0fdf546809bf9dcc495701b96a4b215eb4e88aceaf2f862c22d7d'
 assert sha(P/'trials/092-reference-listening.json')=='3b03ec809cdb9a9231721ab30aa06f2071cb29147013ed81c8ef96182743f787'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==673
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/092.json')['sha256'] and len(engine['identicalPilots'])==340
 voice=read(P/'trials/092-voice-gate.json')
 assert voice['reviewed']==list(range(1,75)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2981760
 assert voice['samples']==sum(c['samples'] for c in cues)==2981760
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'flame092.py') and engine['config']['route']==sha(P/'cook092.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/092-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B36',17)]:
  assert notes['refs']==['B36']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/092.json')['proof'])==read(P/'trials/092.json')['sha256']
 assert e.key=='d10baa60797bc4c6'
 assert read(qa/'encoded.json')['simulation']==sha(P/'flame092.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid092.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='16eae55a5aaba22eb9925917663b8c13bb436545865638b8cd340e90ce4ed5e4'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8201*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==74
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==894 and len(game['previews'])==49
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7307
  gate=a['landmarks']
  from score092 import TICKS,pose
  from verify092 import centres_of
  from grid092 import trace
  rows=trace(engine['folder'])
  assert len(gate)==len(a['projectedPixels'])==68 and set(map(int,gate))==set(TICKS)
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
  assert point(4)['kind']=='upright'
  assert point(5)['cell']['cross']>220
  assert all(point(i)['cell']==dict(upright=228,cross=0) for i in (6,7,8))
  assert point(23)['sample'][1]>point(24)['sample'][1] and point(23)['sample'][4]<point(24)['sample'][4]
  assert point(25)['sample'][3]==0 and point(26)['sample'][3]>0
  assert point(28)['arrows']>point(27)['arrows']>point(26)['arrows']>0
  assert point(32)['sample'][2]>point(30)['sample'][2]>.05
  assert point(41)['cell']['cross']==0 and point(41)['arrows']>0
  assert point(45)['cell']['cross']>point(43)['cell']['cross']>0
  assert all(point(i)['kind']=='pot' and point(i)['arrows'] for i in (48,49,50))
  assert all(point(i)['kind']=='steak' and point(i)['arrows'] for i in (52,53))
  assert all(point(i)['points']==72 for i in (58,59,60,61))
  assert point(63)['lamp'][0]>point(64)['lamp'][0]>0>point(62)['lamp'][0]
  assert point(74)['light']>point(73)['light']<point(72)['light']
  assert a['motionFrames']==sum(a['sideFrames'].values())
  counts=[]
  for c in cues:
   for _,_,idx in c.get('views',[]):
    pair=rows[idx]
    assert len(pair)==2 and all(int(row['id'])==c['id'] for row in pair)
    rowstate=pose(c['id'],int(pair[0]['tick']))
    counts.append(len(centres_of(pair,rowstate,idx)))
  assert len(counts)==7307 and a['colorSamples']==sum(counts)==43842
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==74 and audit['records'][-1]['frames'][-1]==8201
 assert audit['method']==sha(P/'mix092.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==17 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7791, 7886)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe092.cjs' if mode=='player' else f'probe092-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'092/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('092/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-092'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
