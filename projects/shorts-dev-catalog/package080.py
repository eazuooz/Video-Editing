"""Connect a locally verified 080 cut after three recorded comparisons. Preserve prior cuts."""
from verify080 import *
import edit080 as e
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
EN={'2': 'Right through the ring!', '8': 'Look between entries.', '11': 'Start our fountain.', '14': 'At equal intervals,', '15': 'equal steps make a line.', '16': 'See the pink curve?', '20': 'Time runs right.', '23': 'it reaches 3 m.', '24': 'It’s back at 4 seconds.', '26': 'To avoid reading the curve', '27': 'each frame, save', '28': 'one height per second.', '29': 'At 1 second, 1 metre.', '30': 'At 2 seconds, 3 metres.', '35': 'Read the last entry.', '36': 'It stays at 1 m,', '37': 'then jumps to 3 m.', '39': 'The water rises.', '41': 'Join the dots instead?', '44': 'Start at 1 metre.', '45': 'The height gap is 2 m.', '46': 'Add half that gap.', '47': 'That makes 2 m.', '49': 'Go up a quarter.', '53': 'Join them with a ruler.', '58': 'The dots line up.', '61': 'On the curve,', '62': 'it’s 2.25 m.', '64': 'One long segment', '65': 'cuts the corner.', '68': 'Read the curve again.', '69': 'Mark new points.', '75': 'Elsewhere too?', '76': 'Over four seconds,', '79': 'fell from about 30 cm', '80': 'to about 5 cm.', '81': 'See those glints', '82': 'along the pool rim?', '83': 'Let’s light ours up.', '89': 'Right as we land,', '90': 'want the light to flash?', '91': 'The jet drops back.', '92': 'At exactly 4 seconds,', '93': 'the rim lights up.', '95': 'reduce the error.', '97': 'keeps the light in sync.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='04c76ec82c531dfcd9fd455883794d889ce3e6a604ce89b05be9ae56627215e1'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='a78a5ca2ba0c276f08274faebe8412fb66d8a243fb528f1395352325599f0303'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==97 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8656/60))<.001 and a['frames']==8656 and len(a['checks'])==291
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B22',))
  assert t.count('https://www.youtube.com/channel/UCjilYvuOvY3hZTlT2ghecZA')==1
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=97,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'080';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>플래닛 코스터 2 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='e42c035c471cab55'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B22',)}
 assert rec['reviewed']==list(range(1,98))
 assert sha(b/'pilot.json')==read(P/'trials/080.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3481 and len(game['frames'])==1407 and len(set(r['sourcePts'] for r in game['frames']))==1407
 assert sha(P/'rush080.py')==game['impl']
 assert engine['shown']==7249 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from frames080 import validate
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
 d=dict(n=80,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8656/60,version='v1 · 플래닛 코스터 2 · 분수와 불빛의 시간 차이',reviews=summary,holds=[],files=files,frames=8656,unityFrames=7249,unityImages=3481,gameFrames=1407,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8656,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/080.json',d);print('Local packet',sha(P/'delivery/080.json'))


def check_master():
 check_inputs()
 assert h=='d4bf30e3caecc3ca1dab4d0c1f42284c0e878c7354d6fc36ae51284562370668'
 assert sha(P/'trials/080-assembly-source-v1.json')=='f718ff68950ed92d3c03eeb6fc9c5523b71c85ced1b5f686cd16b0ae29d86520'
 assert sha(P/'trials/080-reference-listening.json')=='32ce5b7186f44e4126367339cdcb12737ebe75db10cab660be1493f518c3e49d'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==853
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/080.json')['sha256'] and len(engine['identicalPilots'])==425
 voice=read(P/'trials/080-voice-gate.json')
 assert voice['reviewed']==list(range(1,98)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3148800
 assert voice['samples']==sum(c['samples'] for c in cues)==3148800
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'show080.py') and engine['config']['route']==sha(P/'snackmesh078.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/080-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B22',16)]:
  assert notes['refs']==['B22']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/080.json')['proof'])==read(P/'trials/080.json')['sha256']
 assert e.key=='e42c035c471cab55'
 assert read(qa/'encoded.json')['simulation']==sha(P/'show080.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid080.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='25620854f048ff110ab83660cb0f0697f71d2fb7eb48ba7063b10e91924fdb88'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8656*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==97
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1407 and len(game['previews'])==80
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7249
  gate=a['landmarks']
  from score080 import TICKS,pose
  from pilot080 import projections, witnesses
  assert len(gate)==len(a['projectedPixels'])==85 and set(map(int,gate))==set(TICKS)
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
  assert data(5)==data(40) and data(5)[:4]==[1.5,2.25,1.,2.]
  assert data(37)[:4]==[2,3,3,3]
  assert data(47)[3]==2 and data(49)[3]==1.5 and data(63)[1]-data(63)[3]==.25
  assert data(73)[1]==data(73)[3]==2.25
  assert [round(x,1) for x in data(80)[-2:]]==[29.6,5.1]
  assert data(79)[0]==100/60 and data(80)[0]==113/60
  assert data(87)[:4]==[1.5,2.25,2.25,2.25]
  assert data(92)[0]==4 and data(92)[3]==0
  assert all(bool(point(i)['flags']&4)==(i in (92,93))for i in (91,92,93))
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid080 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(list(witnesses(rowstate))))
  assert len(counts)==7249 and a['colorSamples']==sum(counts)==10971
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==97 and audit['records'][-1]['frames'][-1]==8656
 assert audit['method']==sha(P/'mix080.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7780, 8041)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe080.cjs' if mode=='player' else f'probe080-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'080/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('080/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-080'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
