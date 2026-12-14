"""Connect a locally verified 056 cut after three recorded comparisons. Preserve prior cuts."""
from verify056 import *
import edit056 as e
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
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==60 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(9492/60))<.001 and a['frames']==9492 and len(a['checks'])==180
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A55',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'056';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>셀레스트 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>158.200초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='47c01c2e2535bfc9'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A55',)}
 assert rec['reviewed']==list(range(1,61))
 assert sha(b/'pilot.json')==read(P/'trials/056.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2761 and len(game['frames'])==1764 and len(set(r['sourcePts'] for r in game['frames']))==1764
 assert sha(P/'rush056.py')==game['impl']
 assert engine['shown']==7728 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert all(abs((src-pts[0])*60-local*1000)<=20 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=56,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=9492/60,version='v1 · 점프 꼭대기와 착지 조절',reviews=summary,holds=[],files=files,frames=9492,unityFrames=7728,unityImages=2761,gameFrames=1764,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=9492,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections={str(l['id']):written(l,'en') for l in plan['lines'] if written(l,'en')!=l['en']},humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/056.json',d);print('Local packet',sha(P/'delivery/056.json'))


def check_master():
 check_inputs()
 assert h=='f938946ccc74c9ca5be2df8eca050285b66fbd38b165f483bce5aa681feb4eff'
 assert sha(P/'trials/056-assembly-source.json')=='4df116c0b810412072bebe1316ddf65a23eae898fe5b47b24efaefa263831124'
 assert sha(P/'trials/056-reference-listening.json')=='1aaa55ccfb8109d235c5f1a074ff7433969f59e1694daf5461f314c3e9aeebc8'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==429
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/056.json')['sha256'] and len(engine['identicalPilots'])==377
 voice=read(P/'trials/056-voice-gate.json')
 assert voice['reviewed']==list(range(1,61)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3306240
 notes=read(P/'trials/056-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('A55',16)]:
  assert notes['refs']==['A55']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/056.json')['proof'])==read(P/'trials/056.json')['sha256']
 assert e.key=='47c01c2e2535bfc9'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid056.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='e408d00fff0038e5690123c61c3b442213e8f0531594018d164c3fdd2d0c2550'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==9492*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==60
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1764 and len(game['previews'])==89
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']>a['sectionFramesChecked']
  gate=a['landmarks']
  from score056 import TICKS,pose
  assert len(gate)==49 and set(map(int,gate))==set(TICKS)
  assert len(a['projectedPixels'])==68
  for i,tick in TICKS.items():
   marker=gate[str(i)]
   actors=pose(i,tick)['actors']
   assert marker['frame']==cues[i-1]['start']+cues[i-1]['count']-1
   assert marker['tick']==tick and marker['offsets']==[q['dx'] for q in actors] and marker['heights']==[q['y']for q in actors]
   assert len(marker['rgb'])==len(actors)
   for j,(rgb,q) in enumerate(zip(marker['rgb'],actors,strict=True)):
    r,_,b0=rgb
    assert (r>b0+40 if q['light'] or j==1 else b0>r+40)
  assert gate['36']['offsets']==[.5,.75] and gate['54']['heights']==[.75]
  tested=sum(c['count']*(1+int(c['shot']in ('D2','D3','D5'))) for c in cues if 'views'in c)
  assert a['projectedSamples']==tested and a['sectionFramesChecked']==7728
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-7593600<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==60 and audit['records'][-1]['frames'][-1]==9492
 assert audit['method']==sha(P/'mix056.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==16 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(9120, 9491)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe056.cjs' if mode=='player' else f'probe056-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'056/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('056/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-056'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
