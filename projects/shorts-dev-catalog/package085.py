"""Connect a locally verified 085 cut after three recorded comparisons. Preserve prior cuts."""
from verify085 import *
import edit085 as e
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
EN={'14': 'Line them up instead.', '15': 'Now it’s an orchard.', '19': 'how do we get that gap?', '21': 'Tie string to its base.', '27': 'Pick spots at random', '28': 'but keep a minimum gap.', '29': 'That’s Poisson disk sampling.', '30': 'Why not throw darts', '31': 'until a spot is free?', '32': 'At first, yes.', '33': 'As trees fill in,', '34': 'we keep hitting circles.', '35': 'Measuring from here', '36': 'to every tree takes time.', '37': 'Try again. Miss again.', '45': 'Look in the ring.', '48': 'And the next tree?', '57': 'Three cells away, the two cells', '58': 'between span over 1 m.', '62': 'Put it on the list.', '64': 'But by this tree,', '65': 'we missed 30 times in a row.', '71': 'When the last mark goes,', '72': 'we stop picking spots.', '84': 'Trees or start points,', '85': 'the count stayed fixed.', '86': 'Only the minimum gap changed.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='8736c1ae2c1e9a965d0a6efb7b547fb9bbf20cd09c518c6e2e70848dfb52680a'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='78b25fb231d414cb3f16c3d0bcc90bf2f3b47a6d69ffd531147815178da0a8c9'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==86 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8527/60))<.001 and a['frames']==8527 and len(a['checks'])==258
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B27',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],'Sildur’s Vibrant Shaders',*plan['docs']))
  assert 'Mojang Studios' in t and 'Zyphon' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # English corrections were authored and applied before fixing the game timestamp check.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=86,changedTiming=False,changeSource='1f5eb97ef44e55d70d3a995da68465a800aef60058763fc163281adfbdd73e38'))
 check['files']['en.srt']=sha(en)
 folder=O/'085';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>마인크래프트 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='7ef50011a418f6ee'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B27',)}
 assert rec['reviewed']==list(range(1,87))
 assert sha(b/'pilot.json')==read(P/'trials/085.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3296 and len(game['frames'])==936 and len(set(r['sourcePts'] for r in game['frames']))==936
 assert sha(P/'rush085.py')==game['impl']
 assert engine['shown']==7591 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing085 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing085 import validate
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
 d=dict(n=85,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8527/60,version='v1 · 마인크래프트 · 나무 사이에 틈을 만드는 법',reviews=summary,holds=[],files=files,frames=8527,unityFrames=7591,unityImages=3296,gameFrames=936,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8527,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/085.json',d);print('Local packet',sha(P/'delivery/085.json'))


def check_master():
 check_inputs()
 assert h=='c1e6297a638ae5ae55d6d08c0b53a657e4c5d69284adf0c907af823aae546ec4'
 assert sha(P/'trials/085-assembly-source-v1.json')=='70ca7352ca88561f36d4c29dcf6e155d3d51807ba1943b6c7efe6f69de2cf506'
 assert sha(P/'trials/085-reference-listening.json')=='1a6d5c159330daee43a15fdbec6947a1417e931f49697bbd171bef7745a3377d'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==808
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/085.json')['sha256'] and len(engine['identicalPilots'])==400
 voice=read(P/'trials/085-voice-gate.json')
 assert voice['reviewed']==list(range(1,87)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3087360
 assert voice['samples']==sum(c['samples'] for c in cues)==3087360
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'orchard085.py') and engine['config']['route']==sha(P/'tree085.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/085-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B27',15)]:
  assert notes['refs']==['B27']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/085.json')['proof'])==read(P/'trials/085.json')['sha256']
 assert e.key=='7ef50011a418f6ee'
 assert read(qa/'encoded.json')['simulation']==sha(P/'orchard085.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid085.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='3a1beda6f28a0e27347d31f3def459e8c0b75cab9f7b98cf9f9c46af32af2815'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8527*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==86
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==936 and len(game['previews'])==51
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7591
  gate=a['landmarks']
  from score085 import TICKS,pose
  from pilot085 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==80 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','pitch','active','step','nearest','checks'))
   assert z['count']==len(list(witnesses(end))) and len(z['centres'])==z['count']
   assert z['worstLocal']<13 and a['worstPatch'][0]<13 and a['directLuma'][0]<10
   assert z['dots']==len(end['dots'])//5 and z['trees']==len(end['trees'])//6
   assert all(abs(q*902/1080-m)<.51 for xy,uv in zip(projections(end),z['centres'],strict=True) for q,m in zip(xy,uv,strict=True))
  def point(i):return gate[str(i)]['measurement']
  assert point(4)['step']==59 and point(29)['step']==59
  assert point(25)['nearest']<1 and point(26)['nearest']>1
  assert point(36)['checks']==24
  assert round(point(49)['nearest'],2)==.49 and round(point(61)['nearest'],2)==1.22
  assert abs(point(53)['nearest']-1)<1e-12 and point(54)['nearest']<1
  assert point(56)['checks']==6 and point(60)['checks']==3
  assert point(65)['checks']==30 and point(65)['active']==21 and point(67)['active']==20
  assert point(65)['trees']==point(67)['trees']==24
  assert point(69)['trees']==point(72)['trees']==59
  assert [point(i)['active']for i in (69,70,71,72)]==[3,1,1,0]
  assert point(74)['step']==point(75)['step']==56
  assert point(79)['dots']==point(81)['dots']==point(83)['dots']==100
  assert point(81)['nearest']<.15 and point(83)['nearest']>1
  assert point(84)['dots']==200 and point(86)['trees']==118
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid085 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==7591 and a['colorSamples']==sum(counts)==14278
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==86 and audit['records'][-1]['frames'][-1]==8527
 assert audit['method']==sha(P/'mix085.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==15 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7381, 7524)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe085.cjs' if mode=='player' else f'probe085-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'085/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('085/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-085'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
