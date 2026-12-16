"""Connect a locally verified 089 cut after three recorded comparisons. Preserve prior cuts."""
from verify089 import *
import edit089 as e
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
EN={'3': 'Blue light behind the wall,', '4': 'yellow by the door.', '6': 'Try a greenhouse.', '7': 'Split the air into tiny boxes.', '9': 'Record mist per cell.', '16': 'To draw this mist,', '22': 'Trace from our eye', '23': 'through it to the lamp.', '24': 'Step along that line', '25': 'and read the density at each step.', '27': 'Clear air lets it all through.', '28': 'Through one misty cell,', '29': 'light drops from 100 to 61.', '30': 'One more cell,', '31': 'and it dims again.', '32': 'About 37 left.', '34': 'Read just the nearest cell', '35': 'and the edge looks stepped.', '38': 'Blend along all three axes', '39': 'to soften the edges.', '43': 'and mist ripples.', '48': 'Start at zero,', '49': 'add two per sideways step,', '50': 'three per vertical step.', '53': 'Check the lowest cost,', '54': 'then its neighbours.', '58': 'In our greenhouse the wall', '59': 'diverts it to the door.', '68': 'It spreads across the hall.', '72': 'reaches ten cells down the aisle.', '78': 'Clear a round gap here.', '79': 'Fan off. Mist returns.', '80': 'How much mist is left, and where,', '81': 'affects how much light gets in.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='5ac4651975400bd2ceeeba90bf4ea3c4bb5e6139b174d166477b42db1babe2e3'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='7cf5009146a159422800d7ddd891f0d2b2a364d5a7d795e0f68e727b461ca009'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==81 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8555/60))<.001 and a['frames']==8555 and len(a['checks'])==243
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B32',))
  assert all(t.count(z)==1 for z in (cr['url'],cr['title'],cr['license'],*plan['docs']))
  assert 'Gabriel Faro' in t and 'Valheim' in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 # English corrections were authored and applied before fixing the game timestamp check.
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=81,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'089';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>발헤임 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='6de6b8f240529207'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B32',)}
 assert rec['reviewed']==list(range(1,82))
 assert sha(b/'pilot.json')==read(P/'trials/089.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==2811 and len(game['frames'])==948 and len(set(r['sourcePts'] for r in game['frames']))==948
 assert sha(P/'rush089.py')==game['impl']
 assert engine['shown']==7607 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  from timing089 import SCALE
  assert win['scale']==f'1/{SCALE}'
  assert abs(win['lastMs']-1000*win['lastPts']/SCALE)<1e-5
  assert abs(win['startMs']-1000*win['firstPts']/SCALE)<1e-5
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from timing089 import validate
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
 d=dict(n=89,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8555/60,version='v1 · 발헤임 · 안개가 돌아가는 길과 빛이 오는 길',reviews=summary,holds=[],files=files,frames=8555,unityFrames=7607,unityImages=2811,gameFrames=948,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8555,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,voiceRevision=rec['voiceGate'],viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/089.json',d);print('Local packet',sha(P/'delivery/089.json'))


def check_master():
 check_inputs()
 assert h=='e2d1444e9e39cc9e16f0c17d97f1c6252e02e6d1c1b14aab34533455d2b86979'
 assert sha(P/'trials/089-assembly-source-v1.json')=='e144513a9282b03d9da7c6fff14cdd4baa32c6ee4b34f91ec964a25c974c00fb'
 assert sha(P/'trials/089-reference-listening.json')=='33593f216a8393ce63b590de6499c3ab9cbb3045be0cfaac2fee365212e7545a'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==743
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/089.json')['sha256'] and len(engine['identicalPilots'])==375
 voice=read(P/'trials/089-voice-gate.json')
 assert voice['reviewed']==list(range(1,82)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3123840
 assert voice['samples']==sum(c['samples'] for c in cues)==3123840
 assert timeline['voice']==voice['voice'] and rec['timing']['sha256']==voice['timing']
 assert engine['config']['model']==sha(P/'mist089.py') and engine['config']['route']==sha(P/'farm089.py')
 assert [p['source']for p in read(qa/'levels.json')['items']]==[c['sha256']for c in cues]
 notes=read(P/'trials/089-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B32',19)]:
  assert notes['refs']==['B32']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/089.json')['proof'])==read(P/'trials/089.json')['sha256']
 assert e.key=='6de6b8f240529207'
 assert read(qa/'encoded.json')['simulation']==sha(P/'mist089.py')==rec['simulation']
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid089.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='f77e14f35b0949ca86077a3d43a505d73c3c7729d05144b87864f084b552530c'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==8555*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==81
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==948 and len(game['previews'])==54
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==7607
  gate=a['landmarks']
  from score089 import TICKS,pose
  from verify089 import centres_of
  from grid089 import trace
  rows=trace(engine['folder'])
  assert len(gate)==len(a['projectedPixels'])==75 and set(map(int,gate))==set(TICKS)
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
  assert point(12)['filled']>point(10)['filled']>0
  assert [round(point(i)['light'])for i in (27,29,31,32)]==[100,61,37,37]
  assert not point(34)['smooth'] and point(39)['smooth'] and point(43)['noise']>0
  assert [point(i)['cost'] for i in [49,50,61,63]]==[2,3,14,22]
  assert point(64)['cost'] in range(14,22)
  assert all(point(i)['filled']==point(i)['paired']==240 for i in range(67,73))
  assert point(69)['hall']==6 and point(72)['aisle']==10
  assert point(74)['filled']>point(75)['filled']>point(76)['filled']>0
  assert point(77)['filled']==point(79)['filled']>point(78)['filled']>0
  assert a['motionFrames']==sum(a['sideFrames'].values())
  counts=[]
  for c in cues:
   for _,_,idx in c.get('views',[]):
    pair=rows[idx]
    assert len(pair)==2 and all(int(row['id'])==c['id'] for row in pair)
    rowstate=pose(c['id'],int(pair[0]['tick']))
    counts.append(len(centres_of(pair,rowstate,idx)))
  assert len(counts)==7607 and a['colorSamples']==sum(counts)==45642
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==81 and audit['records'][-1]['frames'][-1]==8555
 assert audit['method']==sha(P/'mix089.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==19 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7601, 7720)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe089.cjs' if mode=='player' else f'probe089-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'089/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('089/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-089'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
