"""Connect a locally verified 081 cut after three recorded comparisons. Preserve prior cuts."""
from verify081 import *
import edit081 as e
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
EN={'3': 'See the robots’ hands.', '4': 'Blue goes first.', '12': 'We tap separately,', '13': 'but can they clap in sync?', '14': 'Do late taps', '15': 'still count?', '17': 'Watch the hands.', '19': 'When Blue claps,', '20': 'Yellow’s hands are apart.', '21': 'Speed up Yellow alone', '22': 'to sync the claps.', '27': 'when the beat hits.', '29': 'Each sound makes a peak.', '34': 'So mark the next beat.', '40': 'to get two gaps', '41': 'plus three tenths of a gap.', '54': 'That leaves 0.35 s.', '56': 'It takes half a second,', '57': 'or 30 frames.', '58': 'Yellow has only 21.', '60': 'About 1.43× as fast.', '61': 'Now they match.', '67': 'What if the gap', '68': 'is that small?', '72': 'Go frame by frame.', '80': 'add a beat.', '82': 'Remember that one frame?', '86': 'See the arms moving?', '89': 'Can moving lights', '90': 'use the same rule?', '93': 'Use the time left', '94': 'to set each speed.', '96': 'Why do claps line up?', '97': 'We set the start.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='363e714c481005e5dbfcb702e2819b7aed887cb26195788af1e252f8cc1deb5b'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='1fce955a8d3b2fd698b1577bbbaf6120eb3a36ac8bbd9352eabd465d15cf6fd9'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==98 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8415/60))<.001 and a['frames']==8415 and len(a['checks'])==294
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B23',))
  assert t.count('https://www.youtube.com/channel/UC0pa_HJivxzXz8iLmMPuwCQ')==1
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=98,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'081';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>오스! · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='2d651b11d6ce3e73'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B23',)}
 assert rec['reviewed']==list(range(1,99))
 assert sha(b/'pilot.json')==read(P/'trials/081.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2744 and len(game['frames'])==1256 and len(set(r['sourcePts'] for r in game['frames']))==628
 assert sha(P/'rush081.py')==game['impl']
 assert engine['shown']==7159 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing081 import validate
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
 d=dict(n=81,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8415/60,version='v1 · 오스! · 늦게 눌러도 박수가 맞는 이유',reviews=summary,holds=[],files=files,frames=8415,unityFrames=7159,unityImages=2744,gameFrames=1256,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8415,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/081.json',d);print('Local packet',sha(P/'delivery/081.json'))


def check_master():
 check_inputs()
 assert h=='4f2ebfcc104acf0d353abb946874b1fbfaffe694c19a89de0ef4d286db451799'
 assert sha(P/'trials/081-assembly-source-v1.json')=='46313d37cd3954c0ef2ad1de61192356d9d998ed21755f1ad0d59ef219185b58'
 assert sha(P/'trials/081-reference-listening.json')=='376b4d4520eeaa2a637e67c14dc71f0da8c678f9d8c9f7fea6fca7daeefa7885'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==906
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/081.json')['sha256'] and len(engine['identicalPilots'])==430
 voice=read(P/'trials/081-voice-gate.json')
 assert voice['reviewed']==list(range(1,99)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3058560
 assert voice['samples']==sum(c['samples'] for c in cues)==3058560
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'beat081.py') and engine['config']['route']==sha(P/'snackmesh078.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/081-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B23',15)]:
  assert notes['refs']==['B23']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/081.json')['proof'])==read(P/'trials/081.json')['sha256']
 assert e.key=='2d651b11d6ce3e73'
 assert read(qa/'encoded.json')['simulation']==sha(P/'beat081.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'display081.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='cf4122661e2628726e7443f7334556252a7765954759851943dc6cb504420fdf'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8415*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==98
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1256 and len(game['previews'])==71
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7159
  gate=a['landmarks']
  from score081 import TICKS,pose
  from pilot081 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==86 and set(map(int,gate))==set(TICKS)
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
  assert data(18)[:4]==[60,69,90,99] and data(18)[6:8]==[1.,.7]
  for i in (6,22,61,95,98):
   assert data(i)[:4]==[60,69,90,90] and data(i)[6:8]==[1.,1.]
   assert math.isclose(data(i)[10],10/7)
  assert data(64)[10]==2 and data(70)[10]==30 and data(72)[6:8]==[0.,1.]
  assert data(79)[:4]==[75,76,90,120] and data(84)[:4]==[89,89,90,120]
  assert math.isclose(data(86)[10],30/31) and data(86)[2:4]==[120,120]
  assert point(95)['flags']==3
  from pulse081 import sync
  fx,duck=sync(timeline)
  levels=read(qa/'levels.json')
  assert levels['effect']==sha(media/'fx.wav') and levels['effectDriver']==sha(P/'pulse081.py')
  assert levels['events']==timeline['soundEvents'] and len(levels['events'])==24
  assert levels['bedEnvelope']==duck
  assert np.array_equal(fx,sf.read(media/'fx.wav',dtype='float32')[0])
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid081 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==7159 and a['colorSamples']==sum(counts)==20879
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==98 and audit['records'][-1]['frames'][-1]==8415
 assert audit['method']==sha(P/'mix081.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==15 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7335, 7572)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe081.cjs' if mode=='player' else f'probe081-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'081/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('081/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-081'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
