"""Connect a locally verified 094 cut after three recorded comparisons. Preserve prior cuts."""
from verify094 import *
import edit094 as e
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
EN={str(i):t for i,t in e.english.items()}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='f648cedaea9118b21b61695c50ccd6ee423ef9b94836e22aed0583b417f4743b'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==EN.get(str(i),plan['lines'][i-1]['en'])
  assert len(sub['en'])*60<=18*(sub['end']-sub['start'])
 return raw
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==64 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(6899/60))<.001 and a['frames']==6899 and len(a['checks'])==192
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 language_files={}
 for token in ['ko','en']:
  name=f'description.{token}.txt'
  original=(dest/name).read_bytes()
  credit=(cr['license']+' · osu!').encode()
  assert original.count(credit)==1
  corrected=original.replace(credit,(cr['license']+' · The Sims 2').encode())
  revised=qa/('revision-'+name)
  if not revised.exists():
   with revised.open('xb') as target:target.write(corrected)
  assert revised.read_bytes()==corrected
  t=corrected.decode('utf8')
  assert 'osu!' not in t and t.count(cr['license']+' · The Sims 2')==1
  language_files[name]=revised
  check['files'][name]=sha(revised)
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B38',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'TheVideoGamingChannel2' in t and ('The Sims 2' in t or '심즈 2' in t)
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # Keep source times for every English correction.
 # English timing was verified before the separate credit correction.
 assert (qa/'en-recheck.json').exists()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=64,changedTiming=False,changeSource='6e43d29c3ea7131a1d9b8aba59b1872dd1e5bce45a19cedb83b3db917d7b76dc'))
 check['files']['en.srt']=sha(en)
 folder=O/'094';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else language_files.get(name,dest/name)).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>심즈 2 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='cde22b035b3552a6'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B38',)}
 assert rec['reviewed']==list(range(1,65))
 assert sha(b/'pilot.json')==read(P/'trials/094.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2466 and len(game['frames'])==858 and len(set(r['sourcePts'] for r in game['frames']))==429
 assert sha(P/'rush094.py')==game['impl']
 assert engine['shown']==6041 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing094 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing094 import validate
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
 d=dict(n=94,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=6899/60,version='v1 · 심즈 2 · 물건마다 붙여 둔 사용법',reviews=summary,holds=[],files=files,frames=6899,unityFrames=6041,unityImages=2466,gameFrames=len(game['frames']),
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=6899,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/094.json',d);print('Local packet',sha(P/'delivery/094.json'))


def check_master():
 check_inputs()
 assert h=='fb861f21a1a1e5b00efdfb4130f86f31448de9f2e7ad0f4f24927b474eb8178b'
 assert sha(P/'trials/094-assembly-source-v1.json')=='f045c14572e2e979f0d32235cd22d004dcc7c468987a79f2b6fe0b7e3a883bbc'
 assert sha(P/'trials/094-reference-listening.json')=='3f09af863d88425f0008b7a5f817fd916ce5217c145e3cf3c8c455da3833a7c0'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==582
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/094.json')['sha256'] and len(engine['identicalPilots'])==290
 voice=read(P/'trials/094-voice-gate.json')
 assert voice['reviewed']==list(range(1,65)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2484480
 assert voice['samples']==sum(c['samples'] for c in cues)==2484480
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'slots094.py') and engine['config']['route']==sha(P/'kitchen094.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/094-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B38',14)]:
  assert notes['refs']==['B38']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/094.json')['proof'])==read(P/'trials/094.json')['sha256']
 assert e.key=='cde22b035b3552a6'
 assert read(qa/'encoded.json')['simulation']==sha(P/'slots094.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid094.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='342227fe913842560ede82caf32b076ad65fe206600eb12bea120d7667bf1610'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==6899*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==64
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==858 and len(game['previews'])==48
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==6041
  gate=a['landmarks']
  from score094 import TICKS,pose
  from verify094 import centres_of
  from grid094 import trace
  rows=trace(engine['folder'])
  assert len(gate)==len(a['projectedPixels'])==58 and set(map(int,gate))==set(TICKS)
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
  assert point(3)['spot']==[1,0]
  assert point(6)['z']<1 and abs(point(5)['z']-point(6)['z'])<.001
  assert point(15)['turn']==point(17)['turn']==90
  assert point(15)['spot']==[1,0] and math.dist(point(17)['spot'],[2,1])<.0001
  assert point(20)['yaw']==0 and point(20)['z']==0
  assert point(22)['door']==point(25)['door']==1 and point(26)['door']==0
  assert math.dist(point(24)['hand'],point(24)['bread'])>.05
  assert point(25)['food']==point(26)['food']==0 and point(27)['food']==1
  assert math.dist(point(27)['hand'],point(27)['bread'])<.0001
  assert point(30)['spot']==[-1,0] and point(32)['yaw']==-90
  assert all(point(i)['x']==-1 and point(i)['z']==0 for i in (33,35,36,37,38))
  assert math.dist(point(36)['bread'],point(37)['bread'])>.2
  assert point(37)['food']==1 and point(38)['food']==0
  assert point(40)['sit']==0 and point(41)['sit']==1
  assert point(41)['energy']==0 and point(42)['energy']==2
  assert all(point(i)['blocked']==1 and point(i)['energy']==0 and point(i)['sit']==0 for i in range(49,52))
  assert point(52)['blocked']==0 and point(53)['sit']==1
  assert point(53)['energy']==0 and point(54)['energy']==2
  assert a['motionFrames']==sum(a['sideFrames'].values())
  counts=[]
  for c in cues:
   for _,_,idx in c.get('views',[]):
    pair=rows[idx]
    assert len(pair)==2 and all(int(row['id'])==c['id'] for row in pair)
    rowstate=pose(c['id'],int(pair[0]['tick']))
    counts.append(len(centres_of(pair,rowstate,idx)))
  assert len(counts)==6041 and a['colorSamples']==sum(counts)==36246
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==64 and audit['records'][-1]['frames'][-1]==6899
 assert audit['method']==sha(P/'mix094.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==14 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6467, 6626)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe094.cjs' if mode=='player' else f'probe094-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'094/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('094/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-094'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
