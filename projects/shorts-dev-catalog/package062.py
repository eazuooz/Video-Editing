"""Connect a locally verified 062 cut after three recorded comparisons. Preserve prior cuts."""
from verify062 import *
import edit062 as e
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
EN={str(i):v for i,v in e.english.items()}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='cd1ab8c3b6d73f6067b93038cac7b5305dbfa7c14f8a1fd708595a3643ce1de4'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==EN.get(str(i),plan['lines'][i-1]['en'])
 return raw
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==76 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10065/60))<.001 and a['frames']==10065 and len(a['checks'])==228
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A63',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=76,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'062';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>에프제로 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>167.75초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='6a85c5df8828e057'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A63',)}
 assert rec['reviewed']==list(range(1,77))
 assert sha(b/'pilot.json')==read(P/'trials/062.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3440 and len(game['frames'])==2160 and len(set(r['sourcePts'] for r in game['frames']))==2160
 assert sha(P/'rush062.py')==game['impl']
 assert engine['shown']==7905 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a==256 for a,b in zip(pts,pts[1:]))
  assert all(src-pts[0]==local*256 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=62,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10065/60,version='v1 · 우편차로 보는 모드 세븐',reviews=summary,holds=[],files=files,frames=10065,unityFrames=7905,unityImages=3440,gameFrames=2160,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10065,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/062.json',d);print('Local packet',sha(P/'delivery/062.json'))


def check_master():
 check_inputs()
 assert h=='cce9eeb403934752e91f1d5c5dbea7582c6ab26c1c04086e8b280c4eae8df4f6'
 assert sha(P/'trials/062-assembly-source.json')=='41118ed8295aebd34e51bec2abde05ad11ea12cc1fe789a48bdcf4a6c8d7ed2b'
 assert sha(P/'trials/062-reference-listening.json')=='5f0eb955283ce49c4a5c04191f72a2be8f6570d817d5e17f61a99e266e7e6c40'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==647
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/062.json')['sha256'] and len(engine['identicalPilots'])==480
 voice=read(P/'trials/062-voice-gate.json')
 assert voice['reviewed']==list(range(1,77)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3310080
 notes=read(P/'trials/062-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('A63',18)]:
  assert notes['refs']==['A63']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/062.json')['proof'])==read(P/'trials/062.json')['sha256']
 assert e.key=='6a85c5df8828e057'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid062.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='c4d5242b74f2869966b590c83eac531a2e16cb25a34a03c2b41cc305d17122a7'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10065*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==76
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==2160 and len(game['previews'])==110
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7905
  gate=a['landmarks']
  from score062 import TICKS,pose,span
  assert len(gate)==len(a['projectedPixels'])==64 and set(map(int,gate))==set(TICKS)
  for i in TICKS:
   tick=span(i)[1]
   mark=gate[str(i)]
   end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   assert mark['measurement']=={k:end[k]for k in ('view','heading','ink','nearRow','farRow','scale','pitch','travel','sweep','corners','height')}
   assert mark['point']==[451,451]
  point=lambda i:gate[str(i)]['measurement']
  assert point(7)['travel']==7 and point(12)['scale']==.6
  assert point(25)['corners'][:2]==[1.5,1.5] and all(abs(x-y)<=math.ulp(x) for x,y in zip(point(28)['corners'][:4],point(29)['corners'][:4],strict=True)) and point(28)['corners'][4:]!=point(29)['corners'][4:]
  assert point(43)['sweep']==6 and point(59)['farRow']==[-6.,6.,6.,6.] and point(59)['nearRow']==[-2.,2.,2.,2.]
  assert point(62)['ink']==1 and point(64)['heading']>0>point(65)['heading']
  assert point(69)['height']==0 and point(74)['height']==1
  assert a['roadFrames']==sum(cnt for i,cnt in a['sideFrames'].items()if point(int(i))['view']in (1,2,6,7,8,9,10))>0
  assert a['widthSamples']>202
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==76 and audit['records'][-1]['frames'][-1]==10065
 assert audit['method']==sha(P/'mix062.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==18 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(9681, 10064)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe062.cjs' if mode=='player' else f'probe062-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'062/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('062/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-062'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
