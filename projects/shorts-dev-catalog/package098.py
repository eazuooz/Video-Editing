"""Connect a locally verified 098 cut after three recorded comparisons. Preserve prior cuts."""
from verify098 import *
import edit098 as e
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
EN={'27': 'sound spreads sideways.', '31': 'Longer than the door width.', '44': 'Let sound follow that path.', '47': 'The door to my right.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='e8a76a097e73cbdcd4ef403313b6b819a5a51c048355bcfe399e538b4dd08d53'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  assert len(EN.get(str(i),sub['en']))*60<=18*(sub['end']-sub['start'])
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='efbce5e5a7f2abd5750853fb146ef0538127a6ee87af154900fa90345e4c95ef'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==69 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8266/60))<.001 and a['frames']==8266 and len(a['checks'])==207
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B43',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license']))
  assert all(t.splitlines().count(url)==1 for url in plan['docs'])
  assert 'GameRiot' in t and 'The Sims 4' in t and 'This project is not endorsed by or affiliated with EA or its licensors.' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # Keep source times for every English correction.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=69,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'098';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>심즈 4 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='2a208004d094fadf'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B43',)}
 assert rec['reviewed']==list(range(1,70))
 assert sha(b/'pilot.json')==read(P/'trials/098.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3795 and len(game['frames'])==1152 and len(set(r['sourcePts'] for r in game['frames']))==576
 assert sha(P/'rush098.py')==game['impl']
 assert sha(b/rec['panels']['path'])==rec['panels']['sha256']
 assert engine['shown']==7114 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing098 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing098 import validate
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
 d=dict(n=98,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8266/60,version='v1 · 심즈 4 · 문을 돌아오는 소리',reviews=summary,holds=[],files=files,frames=8266,unityFrames=engine['shown'],unityImages=len(engine['hashes']),gameFrames=len(game['frames']),
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8266,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/098.json',d);print('Local packet',sha(P/'delivery/098.json'))


def check_master():
 check_inputs()
 assert h=='2683e8f095bdb877c681cb330107c8c97be9f286c40708615759b9a6a22d04f9'
 assert sha(P/'trials/098-assembly-source-v1.json')=='e4d49ff19874b6a42e8aa583280b78bc647999332bd752fd73ea8dce1346db59'
 assert sha(P/'trials/098-reference-listening.json')=='e206c3933ce8278690e3af72a8e3a40d66b6725517342827e88b5793ec14c0ed'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==724
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/098.json')['sha256'] and len(engine['identicalPilots'])==370
 voice=read(P/'trials/098-voice-gate.json')
 assert voice['reviewed']==list(range(1,70)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2446080
 assert voice['samples']==sum(c['samples'] for c in cues)==2446080
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'portal098.py') and engine['config']['route']==sha(P/'room098.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/098-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B43',19)]:
  assert notes['refs']==['B43']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/098.json')['proof'])==read(P/'trials/098.json')['sha256']
 assert e.key=='2a208004d094fadf' and sha(qa/'encoded.json')=='3ee4c4dcb141d8ac6f15d50ac34c9b8bbe559d8818e2b785349d45f40dbfd106'
 assert read(qa/'encoded.json')['simulation']==sha(P/'portal098.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid098.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='1b3771ff493d671a0a9361abedf596864f11d050d93f463bdf31f713a5a29c03'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8266*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==69
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1152 and len(game['previews'])==59
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7114
  gate=a['landmarks']
  from score098 import TICKS,pose
  from verify098 import centres_of
  from grid098 import trace
  rows=trace(engine['folder'])
  assert len(gate)==len(a['projectedPixels'])==63 and set(map(int,gate))==set(TICKS)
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
  check_passages(point)
  assert a['motionFrames']==sum(a['sideFrames'].values())
  counts=[]
  for c in cues:
   for _,_,idx in c.get('views',[]):
    pair=rows[idx]
    assert len(pair)==2 and all(int(row['id'])==c['id'] for row in pair)
    rowstate=pose(c['id'],int(pair[0]['tick']))
    counts.append(len(centres_of(pair,rowstate,idx)))
  assert len(counts)==7114 and a['colorSamples']==sum(counts)==42684
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==69 and audit['records'][-1]['frames'][-1]==8266
 assert audit['method']==sha(P/'mix098.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==19 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6659, 6850)
 proofStereo=read(qa/'stereo.json')
 assert sha(qa/'stereo.json')=='6e9e06e6e8f81df4ac7c1e388fc4789a96bcf3b8535af021a6abf5e4db75d46b'
 assert proofStereo['master']==audit['audio'] and proofStereo['source']==sha(P/'stereo098.py')
 assert [r['frame']for r in proofStereo['strikes']]==[r['start'] for r in timeline['piano']]
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe098.cjs' if mode=='player' else f'probe098-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'098/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('098/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-098'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
