"""Connect a locally verified 058 cut after three recorded comparisons. Preserve prior cuts."""
from verify058 import *
import edit058 as e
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
def english_sidecar():
 # The original EN cue lost its subject after the preceding question changed.
 raw=(dest/'en.srt').read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='43000706e03243488566a075d3353bde9326d1672f491689253978b4173cc655'
 assert raw.count(b'\nhas its own separate marker.\n')==1
 text=raw.replace(b'\nhas its own separate marker.\n',b'\nIt has its own marker.\n')
 for i,(row,sub) in enumerate(zip(text.decode().strip().split('\n\n'),split(),strict=True),1):
  line='It has its own marker.' if i==49 else sub['en']
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),line]
 path=qa/'published-local.en.srt'
 if not path.exists():path.write_bytes(text)
 assert path.read_bytes()==text
 return path
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==65 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8680/60))<.001 and a['frames']==8680 and len(a['checks'])==195
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A58',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(pre=check['files']['en.srt'],post=sha(en),cue=49,subject='lower row',tested=65,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'058';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>트랙매니아 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>144.667초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='a85a22169bafa5ef'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A58',)}
 assert rec['reviewed']==list(range(1,66))
 assert sha(b/'pilot.json')==read(P/'trials/058.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2685 and len(game['frames'])==2118 and len(set(r['sourcePts'] for r in game['frames']))==2118
 assert sha(P/'rush058.py')==game['impl']
 assert engine['shown']==6562 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert all(abs((src-pts[0])*60-local*1000)<=40 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=58,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8680/60,version='v1 · 입력 기록과 전광판 실험',reviews=summary,holds=[],files=files,frames=8680,unityFrames=6562,unityImages=2685,gameFrames=2118,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8680,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections={'49':'It has its own marker.'},englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/058.json',d);print('Local packet',sha(P/'delivery/058.json'))


def check_master():
 check_inputs()
 assert h=='c3e85b316f542a109873732bf54a74c35bb0f41fd97519843944eae35ec3d9e5'
 assert sha(P/'trials/058-assembly-source.json')=='d7b5601de67c3722a1656e13fc138a7b2127a489679f29990facae0979105c33'
 assert sha(P/'trials/058-reference-listening.json')=='ddaf5138c2d202131a68316c0a67fda6f18fe19d757da9a4d617467346ceeb51'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==525
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/058.json')['sha256'] and len(engine['identicalPilots'])==503
 voice=read(P/'trials/058-voice-gate.json')
 assert voice['reviewed']==list(range(1,66)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2828160
 notes=read(P/'trials/058-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('A58',22)]:
  assert notes['refs']==['A58']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/058.json')['proof'])==read(P/'trials/058.json')['sha256']
 assert e.key=='a85a22169bafa5ef'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid058.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='d31e4293f938d6f8196be89d7ab8c18f401089e5b01a6117538c1e80fcb6251b'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8680*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==65
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==2118 and len(game['previews'])==109
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==6562
  gate=a['landmarks']
  from score058 import TICKS,pose
  assert len(gate)==len(a['projectedPixels'])==52 and set(map(int,gate))==set(TICKS)
  for i,tick in TICKS.items():
   mark=gate[str(i)]
   end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   assert mark['measurement']=={k:end[k] for k in ('pathA','pathB','travel','index','lamps','lit','phase','count') if k in end}
   (r,g,blue),=mark['rgb']
   assert abs(r-blue)>40
  point=lambda i:gate[str(i)]['measurement']
  assert point(20)['pathA'][2]==-2 and point(20)['pathB'][2]==0
  assert point(21)['pathA'][3:]==point(21)['pathB'][3:]==[-1,-2,-3]
  assert point(40)['lamps'][:5]==[0,0,1,0,0] and point(42)['lamps'][5:]==[0,1,0,0,0]
  assert point(59)['lamps']==point(63)['lamps']
  assert [i for i,q in enumerate(point(59)['lamps']) if q]==[2,8,10,11,12,13,14,18,22]
  assert [point(i)['count'] for i in (59,63)]==[25,5] and a['lampSamples']>3885
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-6944000<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==65 and audit['records'][-1]['frames'][-1]==8680
 assert audit['method']==sha(P/'mix058.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==22 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(8362, 8679)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe058.cjs' if mode=='player' else f'probe058-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'058/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('058/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-058'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
