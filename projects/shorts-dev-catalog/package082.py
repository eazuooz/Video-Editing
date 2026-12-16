"""Connect a locally verified 082 cut after three recorded comparisons. Preserve prior cuts."""
from verify082 import *
import edit082 as e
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
EN={'7': 'let’s test it.', '20': 'Why find the same path', '21': 'fifteen times?', '26': 'Grass to bridge,', '27': 'then to the far bank.', '33': 'the gaps stay fixed.', '36': 'Keep those gaps.', '38': 'The ring is over water.', '40': 'Its spot is on dry land.', '41': 'Can it go straight?', '42': 'Water blocks the way.', '43': 'Before the bridge,', '44': 'it turns inwards.', '49': 'One goes straight.', '50': 'Four take a detour.', '51': 'With three rows,', '52': '12 of 15 turn.', '53': 'Over half.', '56': 'Widen the bridge.', '57': 'Two ends per row.', '58': 'Six take a detour.', '59': 'If all five spots fit,', '70': 'yet its ring moves on.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='eda2a1443ff44be206268549697e88dda15f3c4668ec8151e1e67d14d5428aeb'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='de4877fddb185e9aad5291ae09225058741a9147fb1052eea3e1adeec3a779fc'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==72 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(6809/60))<.001 and a['frames']==6809 and len(a['checks'])==216
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B24',))
  assert t.count('https://www.youtube.com/channel/UCWR3MhgQDiF39eUgoMqiReg')==1
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=72,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'082';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>피크민 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='52e93dd90fb8e417'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B24',)}
 assert rec['reviewed']==list(range(1,73))
 assert sha(b/'pilot.json')==read(P/'trials/082.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2534 and len(game['frames'])==944 and len(set(r['sourcePts'] for r in game['frames']))==944
 assert sha(P/'rush082.py')==game['impl']
 assert engine['shown']==5865 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing082 import validate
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
 d=dict(n=82,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=6809/60,version='v1 · 피크민 · 좁은 다리와 대열',reviews=summary,holds=[],files=files,frames=6809,unityFrames=5865,unityImages=2534,gameFrames=944,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=6809,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/082.json',d);print('Local packet',sha(P/'delivery/082.json'))


def check_master():
 check_inputs()
 assert sha(qa/'encoded.json')=='4d008d692754bbdce09e97307dd3f3d9fc543100ee206f6ee16c39ddc1af8360'
 for variant,record in read(qa/'encoded.json')['packets'].items():
  assert record['video']['count']==6809 and record['result']==sha(dest/variant)
  assert record['previous']==sha(W/('edition082-'+rec['firstMix']['key'])/variant)
 assert h=='a08422485d24be109666d0378ae7795ac724ec5316e4936f7e2f021b4d16c31b'
 assert sha(P/'trials/082-assembly-source-v2.json')=='96c6e90676c74f4db7361fd80c12ef1b62fe8132729452da54d71ee607e6ac8a'
 assert sha(P/'trials/082-reference-listening.json')=='25fec24dfcf8e06c3a4a529759dee929c0bc0dfd2db5414d8b4612101ccd74f6'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==668
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/082.json')['sha256'] and len(engine['identicalPilots'])==330
 voice=read(P/'trials/082-voice-gate.json')
 assert voice['reviewed']==list(range(1,73)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2415360
 assert voice['samples']==sum(c['samples'] for c in cues)==2415360
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'herd082.py') and engine['config']['route']==sha(P/'flockrig082.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/082-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B24',15)]:
  assert notes['refs']==['B24']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/082.json')['proof'])==read(P/'trials/082.json')['sha256']
 assert e.key=='52e93dd90fb8e417'
 assert read(qa/'encoded.json')['simulation']==sha(P/'herd082.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'display082.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='aaf0abd75fcd0f74d33ca35782541b0badf489077afdc9dfbd3c1aeabd7a3ecf'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==6809*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==72
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==944 and len(game['previews'])==51
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==5865
  gate=a['landmarks']
  from score082 import TICKS,pose
  from pilot082 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==66 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','pitch','wet','step','detour'))
   assert z['count']==len(list(witnesses(end))) and len(z['centres'])==z['count']
   assert z['worstLocal']<17
   assert all(abs(q*902/1080-m)<.51 for xy,uv in zip(projections(end),z['centres'],strict=True) for q,m in zip(xy,uv,strict=True))
  def point(i):return gate[str(i)]['measurement']
  for i,counts in {34:(0,0),38:(8,12),52:(12,12),57:(6,6),58:(6,6),60:(0,0),62:(0,8),65:(0,4),66:(0,0)}.items():
   assert (point(i)['wet'],point(i)['detour'])==counts
  assert point(72)['heroX']==point(34)['heroX']==3.24
  assert point(38)['heroX']==1.2 and point(58)['heroX']==2.3
  assert 1.2<point(62)['heroX']<3.24
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid082 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==5865 and a['colorSamples']==sum(counts)==51574
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==72 and audit['records'][-1]['frames'][-1]==6809
 assert audit['method']==sha(P/'mix082.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==15 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6248, 6364)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe082.cjs' if mode=='player' else f'probe082-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'082/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('082/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-082'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
