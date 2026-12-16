"""Connect a locally verified 095 cut after three recorded comparisons. Preserve prior cuts."""
from verify095 import *
import edit095 as e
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
 assert sha(raw)=='65cc5b617541495e7a783b3d123e50130316c43716775d05fbad4669eb07e24d'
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
 assert len(split())==70 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(7808/60))<.001 and a['frames']==7808 and len(a['checks'])==210
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 language_files={}
 for token in ['ko','en']:
  name=f'description.{token}.txt'
  original=(dest/name).read_bytes()
  credit=(cr['license']+' · osu!').encode()
  assert original.count(credit)==1
  corrected=original.replace(credit,(cr['license']+' · Asphalt 9').encode())
  revised=qa/('revision-'+name)
  if not revised.exists():
   with revised.open('xb') as target:target.write(corrected)
  assert revised.read_bytes()==corrected
  t=corrected.decode('utf8')
  assert 'osu!' not in t and t.count(cr['license']+' · Asphalt 9')==1
  language_files[name]=revised
  check['files'][name]=sha(revised)
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B39',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'Android Gameplay Channel HD' in t and ('Asphalt 9' in t or '아스팔트 9' in t)
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # Keep source times for every English correction.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=70,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'095';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else language_files.get(name,dest/name)).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>아스팔트 9 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='acdbad4d51351048'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B39',)}
 assert rec['reviewed']==list(range(1,71))
 assert sha(b/'pilot.json')==read(P/'trials/095.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2808 and len(game['frames'])==910 and len(set(r['sourcePts'] for r in game['frames']))==455
 assert sha(P/'rush095.py')==game['impl']
 assert engine['shown']==6898 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing095 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing095 import validate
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
 d=dict(n=95,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=7808/60,version='v1 · 아스팔트 9 · 차선 위 한 점의 색',reviews=summary,holds=[],files=files,frames=7808,unityFrames=engine['shown'],unityImages=len(engine['hashes']),gameFrames=len(game['frames']),
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=7808,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/095.json',d);print('Local packet',sha(P/'delivery/095.json'))


def check_master():
 check_inputs()
 assert h=='25696a8a6e884427df53d861841f9c78d483726be460483a797fcac6ae0a84d6'
 assert sha(P/'trials/095-assembly-source-v1.json')=='938b23abffde5f22549a57263fc1ddb7f1e6295368e7c7d143916fed9e503653'
 assert sha(P/'trials/095-reference-listening.json')=='253db6f802654de2d16d3110baf82172a263653a2b935cdf09b340b479aa83b8'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==639
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/095.json')['sha256'] and len(engine['identicalPilots'])==320
 voice=read(P/'trials/095-voice-gate.json')
 assert voice['reviewed']==list(range(1,71)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2881920
 assert voice['samples']==sum(c['samples'] for c in cues)==2881920
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'tiles095.py') and engine['config']['route']==sha(P/'street095.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/095-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B39',16)]:
  assert notes['refs']==['B39']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/095.json')['proof'])==read(P/'trials/095.json')['sha256']
 assert e.key=='acdbad4d51351048'
 assert read(qa/'encoded.json')['simulation']==sha(P/'tiles095.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid095.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='7448d074181b593059e7b0866538847be55c9f2a2266ac02d20ff88b1e05bf19'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==7808*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==70
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==910 and len(game['previews'])==50
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==6898
  gate=a['landmarks']
  from score095 import TICKS,pose
  from verify095 import centres_of
  from grid095 import trace
  rows=trace(engine['folder'])
  assert len(gate)==len(a['projectedPixels'])==64 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==val for k,val in report_state(end).items())
   assert z['worstLocal']<13 and a['worstPatch'][0]<13 and a['directLuma'][0]<10
   idx=cues[i-1]['views'][-1][2]
   assert z['markers']==len(z['centres'])==6 and z['centres']==centres_of(rows[idx],end,idx).tolist()
  def point(i):return gate[str(i)]['measurement']
  assert [point(k)['east'][27] for k in (20,21,22)]==[1,2,3]
  assert point(36)['hit']==[0,1,3] and point(38)['hit']==[0,1,3]
  assert [point(k)['count'] for k in (43,44,45,47,48)]==[0,0,16,16,64]
  assert [point(k)['count'] for k in (52,53,58,62)]==[96,64,64,128]
  assert point(52)['east']==point(53)['east']==point(62)['east']
  assert point(64)['east'][27]==2 and point(70)['east'][27]==3
  assert a['motionFrames']==sum(a['sideFrames'].values())
  counts=[]
  for c in cues:
   for _,_,idx in c.get('views',[]):
    pair=rows[idx]
    assert len(pair)==2 and all(int(row['id'])==c['id'] for row in pair)
    rowstate=pose(c['id'],int(pair[0]['tick']))
    counts.append(len(centres_of(pair,rowstate,idx)))
  assert len(counts)==6898 and a['colorSamples']==sum(counts)==41388
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==70 and audit['records'][-1]['frames'][-1]==7808
 assert audit['method']==sha(P/'mix095.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6934, 7077)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe095.cjs' if mode=='player' else f'probe095-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'095/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('095/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-095'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
