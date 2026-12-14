"""Connect a locally verified 045 cut after three recorded comparisons. Preserve prior cuts."""
from verify045 import *
import edit045 as e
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
 assert len(split())==48 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(7182/60))<.001 and a['frames']==7182 and len(a['checks'])==144
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A40',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'045';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>셀레스트 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>119.700초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='99d5c80e16a6187a'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A40',)}
 assert rec['reviewed']==list(range(1,49))
 assert sha(b/'pilot.json')==read(P/'trials/045.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==1369 and len(game['frames'])==733 and len(set(r['sourcePts'] for r in game['frames']))==733
 assert sha(P/'rush045.py')==game['impl']
 assert engine['shown']==6449 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/1000'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert all(abs((src-pts[0])*60-local*1000)<=60 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=45,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=7182/60,version='v1 · 딸기와 착지 조건',reviews=summary,holds=[],files=files,frames=7182,unityFrames=6449,unityImages=1369,gameFrames=733,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=7182,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections={str(l['id']):written(l,'en') for l in plan['lines'] if written(l,'en')!=l['en']},humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/045.json',d);print('Local packet',sha(P/'delivery/045.json'))


def check_master():
 check_inputs()
 assert h=='78bdcd8c983cda6c02057ed9cbd366432a853a15d04bd8c0c45ab74a83349eb7'
 assert sha(P/'trials/045-assembly-source.json')=='a3a622b4283ebe4c602deb30c8cb79fb0fb662cee72aad92084b36bfa4ae0e96'
 assert sha(P/'trials/045-reference-listening.json')=='18d45ff88c9fadc4d6897acec26637d385aca154a87a80414add9b825f7e7a77'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==300
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/045.json')['sha256'] and len(engine['identicalPilots'])==185
 voice=read(P/'trials/045-voice-gate.json')
 assert voice['reviewed']==list(range(1,49)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==2509440
 notes=read(P/'trials/045-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('A40',15)]:
  assert notes['refs']==['A40']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/045.json')['proof'])==read(P/'trials/045.json')['sha256']
 assert e.key=='99d5c80e16a6187a'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid045.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='672ff17a3b6d945fa530c02cd5a70b5d9c0c716dd1428216f39e7c1f27421817'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==7182*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==48
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==733 and len(game['previews'])==37
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert set(a['footPixels'])==set(a['sideFrames'])
  assert all(r[1]>100 for r in a['footPixels'].values())
  gate=a['landmarks']
  assert gate['14'][4]<gate['15'][4]==0
  assert gate['24'][2]==gate['24'][4]<0 and gate['25'][2]==gate['25'][4]==0
  assert gate['32'][3]>gate['33'][3]<gate['34'][3]
  assert gate['38'][2]==0>gate['38'][4] and gate['48'][2]<0==gate['48'][4]
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-5745600<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==48 and audit['records'][-1]['frames'][-1]==7182
 assert audit['method']==sha(P/'mix045.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==15 and len(report['sourceWindows'])==4
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']==plan['refmap']
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6437, 6613)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe045.cjs' if mode=='player' else f'probe045-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'045/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('045/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-045'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
