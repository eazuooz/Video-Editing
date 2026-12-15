"""Connect a locally verified 071 cut after three recorded comparisons. Preserve prior cuts."""
from verify071 import *
import edit071 as e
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
EN={'2': 'Did the car touch the ball?', '12': 'See the car in the distance?', '13': 'Do we need to check that one in detail too?', '15': 'Mark the far left and right edges.', '22': 'and follows the crate’s outer edges.', '29': 'If those edges are apart,', '30': 'there’s no need to check other directions.', '32': 'That leaves eight of the original 66 pairs.', '33': 'Looking for possible contacts first', '34': 'is called the broad phase.', '39': 'Perpendicular to the long edges,', '40': 'lay a ruler across the gap.', '45': 'These two overlap in width and depth,', '46': 'and in height too.', '54': 'the surfaces meet at one point.', '64': 'What about an arena like this?', '68': 'Pick any two points inside.', '69': 'If every connecting segment stays inside, the shape is convex.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='c6c34b8d2a2129e735dc81f0de90b817f241855ae5da34f18a1db0c561cf8f41'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='e68182828418f0de55f518d2d335a42d7ed03bcb602bebc82cbd8bbbb079b4e0'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==80 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10047/60))<.001 and a['frames']==10047 and len(a['checks'])==240
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B12',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=80,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'071';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>로켓 리그 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='301641ecd7a6f4ea'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B12',)}
 assert rec['reviewed']==list(range(1,81))
 assert sha(b/'pilot.json')==read(P/'trials/071.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3338 and len(game['frames'])==1674 and len(set(r['sourcePts'] for r in game['frames']))==1674
 assert sha(P/'rush071.py')==game['impl']
 assert engine['shown']==8373 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert all(abs((src-pts[0])*60-local*1000)<500 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=71,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10047/60,version='v1 · 로켓 리그와 창고에서 찾은 접촉 조건',reviews=summary,holds=[],files=files,frames=10047,unityFrames=8373,unityImages=3338,gameFrames=1674,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10047,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/071.json',d);print('Local packet',sha(P/'delivery/071.json'))


def check_master():
 check_inputs()
 assert h=='e1478c73835567adb515023a1cc10dd510ef74090e20ef92f55b970918f5591a'
 assert sha(P/'trials/071-assembly-source-v1.json')=='ad4f449cfde8906dbd2dd721e2ee6898a9cc438ba693c086665bab007c0705b8'
 assert sha(P/'trials/071-reference-listening.json')=='62674c08aaee3511b7cd22b1d96ecca2c4aaa495d5b5ff2b7c6865a0346ddcc2'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==677
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/071.json')['sha256'] and len(engine['identicalPilots'])==590
 voice=read(P/'trials/071-voice-gate.json')
 assert voice['reviewed']==list(range(1,81)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3342720
 notes=read(P/'trials/071-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B12',14)]:
  assert notes['refs']==['B12']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/071.json')['proof'])==read(P/'trials/071.json')['sha256']
 assert e.key=='301641ecd7a6f4ea'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid071.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='af3be2c98e5ce0c8d20af8957317de1a116e86400411f5280071e7eed84fcfc2'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10047*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==80
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1674 and len(game['previews'])==92
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==8373
  gate=a['landmarks']
  from score071 import TICKS,pose
  from pilot071 import projections
  assert len(gate)==len(a['projectedPixels'])==68 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','pitch','amount','flags','step','marks','spans'))
   assert z['count']==len(end['boxes'])//9+len(end['balls'])//5 and len(z['centres'])==z['count']
   assert z['worstLocal']<17
   assert all(abs(q*902/1080-m)<.51 for xy,uv in zip(projections(end),z['centres'],strict=True) for q,m in zip(xy,uv,strict=True))
  def point(i):return gate[str(i)]['measurement']
  assert point(3)['pitch']==90 and point(5)['pitch']==17 and round(point(5)['amount']*100)==69
  assert [point(i)['step']for i in [8,9,10,32,47]]==[11,21,66,8,2]
  assert [round((point(i)['spans'][1]-point(i)['spans'][0])*100)for i in (18,19,23)]==[160,165,74]
  assert 0.0576<point(42)['marks'][0]-point(42)['marks'][3]<0.0577
  assert round(point(46)['amount']*100)==27
  assert [round(point(i)['amount']*100)for i in (53,56,59,61)]==[0,5,0,5]
  assert [point(i)['step']for i in (76,77,80)]==[0,1,1]
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid071 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(rowstate['boxes'])//9+len(rowstate['balls'])//5)
  assert len(counts)==8373 and a['colorSamples']==sum(counts)==32113
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==80 and audit['records'][-1]['frames'][-1]==10047
 assert audit['method']==sha(P/'mix071.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==14 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(8826, 9128)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe071.cjs' if mode=='player' else f'probe071-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'071/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('071/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-071'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
