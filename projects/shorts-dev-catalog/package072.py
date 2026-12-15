"""Connect a locally verified 072 cut after three recorded comparisons. Preserve prior cuts."""
from verify072 import *
import edit072 as e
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
EN={'5': 'Pick a path at each fork.', '7': 'Fail a delivery and', '11': 'Use a starting number called a seed.', '15': 'will the next fork change too?', '20': 'the route gets 9 and turns left.', '27': 'We can only move one lane sideways,', '32': 'Try a new map if either path stays dark.', '36': 'Of ten types of delivery cards,', '39': 'Draw three cards with equal odds each time.', '40': 'Even if two gold cards appear together,', '41': 'that counts as one set with gold.', '42': 'I drew 10,000 sets of three cards.', '45': 'but three give us about a 27% chance of gold.', '46': 'What changes if we play these cards', '47': 'together instead of one by one?', '51': 'A stamp adds a ticket per crate.', '54': 'But the extra crates get stamps too,', '58': 'Move spends one fuel to earn a ticket.', '59': 'Rest returns the fuel and the Move card.', '63': 'Cards and fuel keep coming back,', '65': 'If Rest no longer gives back fuel,', '66': 'we can’t take another step.', '69': 'Players who picked the cart won 74% of the time.', '70': 'Those who passed won 26%.', '73': 'Both beginner groups won 20%.', '74': 'Both expert groups won 80%.', '77': 'Your hand is cleared after delivery,', '78': 'but the stamp can turn up in future runs.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='48f476dbe189b78274e85567017c4cee04651af52239691c3806f62c78a69780'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='048d91bf7f0063551190432508ae83e16ec6715f0a58e5a5c3782ab9e4b67ec0'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==80 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10401/60))<.001 and a['frames']==10401 and len(a['checks'])==240
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B13',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=80,changedTiming=False,changeSource=sha(Path(__file__))))
 check['files']['en.srt']=sha(en)
 folder=O/'072';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>슬레이 더 스파이어 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='f18f6bf7d6282b61'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B13',)}
 assert rec['reviewed']==list(range(1,81))
 assert sha(b/'pilot.json')==read(P/'trials/072.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3458 and len(game['frames'])==1814 and len(set(r['sourcePts'] for r in game['frames']))==904
 assert sha(P/'rush072.py')==game['impl']
 assert engine['shown']==8587 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/29937'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  from frames072 import validate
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
 d=dict(n=72,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10401/60,version='v1 · 슬레이 더 스파이어와 산길 배달 실험',reviews=summary,holds=[],files=files,frames=10401,unityFrames=8587,unityImages=3458,gameFrames=1814,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10401,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/072.json',d);print('Local packet',sha(P/'delivery/072.json'))


def check_master():
 check_inputs()
 assert h=='8c2676e478c37bd932557ba4503fdc98bb8a72bd77cb89fdf47652f636ad2688'
 assert sha(P/'trials/072-assembly-source-v1.json')=='185bde33ea87b1fdcc913e3b8db6998fe199a6f2c20959037328ab107d775ecb'
 assert sha(P/'trials/072-reference-listening.json')=='cac3a22cf36ab3b6088f457e2dbc3a5d0588804047bd5b504e3112d54e83c722'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==686
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/072.json')['sha256'] and len(engine['identicalPilots'])==688
 voice=read(P/'trials/072-voice-gate.json')
 assert voice['reviewed']==list(range(1,81)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3536640
 notes=read(P/'trials/072-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B13',10)]:
  assert notes['refs']==['B13']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/072.json')['proof'])==read(P/'trials/072.json')['sha256']
 assert e.key=='f18f6bf7d6282b61'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid072.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='835c42abfd096dd33cc150e447839cbec74525a21a55e9aa362f10801434f38f'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10401*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==80
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1814 and len(game['previews'])==97
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==8587
  gate=a['landmarks']
  from score072 import TICKS,pose
  from pilot072 import projections
  assert len(gate)==len(a['projectedPixels'])==68 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','pitch','flags','step','marks','stats'))
   assert z['count']==len(end['things'])//9 and len(z['centres'])==z['count']
   assert z['worstLocal']<17
   assert all(abs(q*902/1080-m)<.51 for xy,uv in zip(projections(end),z['centres'],strict=True) for q,m in zip(xy,uv,strict=True))
  def point(i):return gate[str(i)]['measurement']
  assert point(20)['stats']==[20,9,0] and point(25)['stats']==[54,20,1]
  assert [point(i)['stats'][1] for i in (31,32)]==[1,2]
  assert point(42)['stats'][:2]==[10000,2719]
  assert [point(i)['step']for i in [49,50,51,53,54,55,56]]==[4,8,6,10,11,12,12]
  assert [point(i)['stats']for i in (57,59,64,66)]==[[1,1,0],[1,1,1],[1,1,3],[1,0,1]]
  assert point(70)['marks'][1::2]==[74,26] and point(74)['marks'][1::2]==[20,20,80,80]
  assert point(77)['stats']==[0,0,0] and point(78)['stats']==[0,0,1]
  assert a['motionFrames']==sum(a['sideFrames'].values())
  from grid072 import trace
  rows=trace(engine['folder'])
  counts=[]
  for c in cues:
   if c['id'] not in TICKS:continue
   for _,_,idx in c['views']:
    row,=rows[idx]
    assert int(row['id'])==c['id']
    rowstate=pose(c['id'],int(row['tick']))
    counts.append(len(rowstate['things'])//9)
  assert len(counts)==8587 and a['colorSamples']==sum(counts)==80435
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==80 and audit['records'][-1]['frames'][-1]==10401
 assert audit['method']==sha(P/'mix072.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==10 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(9517, 9799)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe072.cjs' if mode=='player' else f'probe072-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'072/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('072/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-072'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
