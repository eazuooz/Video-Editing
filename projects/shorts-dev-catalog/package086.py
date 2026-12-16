"""Connect a locally verified 086 cut after three recorded comparisons. Preserve prior cuts."""
from verify086 import *
import edit086 as e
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
EN={'5': 'Make a grid.', '6': 'Only four directions.', '7': 'Barn to the right?', '8': 'A wall blocks us.', '12': 'Each neighbor is one away', '13': 'and the next is two.', '14': 'Walls block the way.', '15': 'Numbers spread through the gate.', '17': 'One cell down, just 14.', '18': 'Find a number one lower.', '19': 'Draw an arrow toward it.', '20': 'Mark every other cell', '21': 'but leave zero blank.', '22': 'Down one cell.', '23': 'The barn is farther away,', '24': 'but the gate is one step closer.', '26': 'Count down to zero. We’re there.', '27': 'Even with several rows,', '28': 'one map guides them all.', '29': 'This map of arrows', '31': 'What if each looks alone?', '32': 'The first cart checks here.', '33': 'The next checks the same cells.', '34': 'Count repeat visits too.', '35': 'That makes 1,940 visits.', '36': 'Start at the barn instead:', '38': 'Still, at every step,', '39': 'we need to read the arrow.', '42': 'In Age of Empires IV,', '43': 'what did the team measure?', '44': 'They tried one rider, ten,', '46': 'From one rider to 200,', '47': 'map time grew about 4.5×.', '48': 'Total steering time', '49': 'grew about 70×.', '54': 'Choosing a direction and taking turns', '55': 'are different tasks.', '56': 'Pushed off course?', '57': 'Go back to the old path?', '60': 'But close the gate...', '61': 'and the old route is cut.', '62': 'Count again. No path from here.', '63': 'For just one rider,', '64': 'do we need a full map?', '65': 'Let’s try one cart.', '66': 'Right beside the barn,', '67': 'we check start and goal.', '68': 'Just two cells.', '69': 'Building a whole map', '70': 'still takes 109 cells.', '71': 'So ask this first.', '72': 'Do they share a goal?', '73': 'Can all use the same gate?', '74': 'If so, one map of arrows'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='c37d2ac1b4eda7e2c12c6bb7c68cbece75b7f36fa2e8fe4a1600b41ba8366be7'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='4ec0d078397ed748dc552078cd150988a6b568d253aa13264f5dbfb90f98bec2'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==75 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(7840/60))<.001 and a['frames']==7840 and len(a['checks'])==225
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B28',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'Swaggy Professor' in t and 'GDC 2022' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # English corrections were authored and applied before fixing the game timestamp check.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=75,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'086';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>에이지 오브 엠파이어 4 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='83a251efa2a3fbc6'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B28',)}
 assert rec['reviewed']==list(range(1,76))
 assert sha(b/'pilot.json')==read(P/'trials/086.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3501 and len(game['frames'])==984 and len(set(r['sourcePts'] for r in game['frames']))==984
 assert sha(P/'rush086.py')==game['impl']
 assert engine['shown']==6856 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing086 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing086 import validate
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
 d=dict(n=86,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=7840/60,version='v1 · 에이지 오브 엠파이어 4 · 스무 대가 함께 쓰는 방향 지도',reviews=summary,holds=[],files=files,frames=7840,unityFrames=6856,unityImages=3501,gameFrames=984,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=7840,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/086.json',d);print('Local packet',sha(P/'delivery/086.json'))


def check_master():
 check_inputs()
 assert h=='835b4cda88f66b58fc1cc74cb9c9a01e1b6826bc1662b8e2480091c0d6992acd'
 assert sha(P/'trials/086-assembly-source-v1.json')=='b0e1d17ff78fb670e0de4c8310f8cfa5dd56f89ec246a535f7f8805cf0b09985'
 assert sha(P/'trials/086-reference-listening.json')=='2333a72b3716b42b490df74579758562542a7aee46b2da11996aa31dcd52c0bb'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==702
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/086.json')['sha256'] and len(engine['identicalPilots'])==345
 voice=read(P/'trials/086-voice-gate.json')
 assert voice['reviewed']==list(range(1,76)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2784000
 assert voice['samples']==sum(c['samples'] for c in cues)==2784000
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'field086.py') and engine['config']['route']==sha(P/'cart086.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/086-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B28',14)]:
  assert notes['refs']==['B28']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/086.json')['proof'])==read(P/'trials/086.json')['sha256']
 assert e.key=='83a251efa2a3fbc6'
 assert read(qa/'encoded.json')['simulation']==sha(P/'field086.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid086.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='2a687dac73ee909c4e535a0fdfc7ba2ff899b1d7742b8676804b6333e2ce596e'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==7840*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==75
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==984 and len(game['previews'])==52
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==6856
  gate=a['landmarks']
  from score086 import TICKS,pose
  from pilot086 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==69 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','pitch','active','step','nearest','checks'))
   assert z['count']==len(list(witnesses(end))) and len(z['centres'])==z['count']
   assert z['worstLocal']<13 and a['worstPatch'][0]<13 and a['directLuma'][0]<10
   assert z['arrows']==len(end['arrows'])//6 and z['carts']==len(end['carts'])//6
   assert all(abs(q*902/1080-m)<.51 for xy,uv in zip(projections(end),z['centres'],strict=True) for q,m in zip(xy,uv,strict=True))
  def point(i):return gate[str(i)]['measurement']
  assert point(3)['carts']==20
  assert point(15)['step']==109 and point(16)['step']==15
  assert point(19)['arrows']==1 and point(21)['arrows']==108
  assert point(22)['step']==1 and point(26)['step']==15
  assert point(35)['step']==1940 and point(35)['active']==20
  assert point(37)['step']==109 and point(40)['checks']==330
  assert point(51)['carts']==point(53)['carts']==2
  assert point(59)['step']==14 and point(59)['arrows']==108
  assert point(61)['active']==109 and point(62)['active']==54
  assert point(65)['carts']==1 and point(68)['step']==2
  assert point(70)['step']==109 and point(75)['checks']==330
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid086 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==6856 and a['colorSamples']==sum(counts)==13098
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==75 and audit['records'][-1]['frames'][-1]==7840
 assert audit['method']==sha(P/'mix086.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==14 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6407, 6562)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe086.cjs' if mode=='player' else f'probe086-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'086/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('086/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-086'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
