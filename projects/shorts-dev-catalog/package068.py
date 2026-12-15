"""Connect a locally verified 068 cut after three recorded comparisons. Preserve prior cuts."""
from verify068 import *
import edit068 as e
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
EN={'15': 'We don’t have to slide every name over.', '16': 'If the order doesn’t matter,',
 '17': 'move just the last name into the gap.', '22': 'Now let’s lock in the list.',
 '26': 'Light it up if the coin lands heads.', '29': 'We just got heads.', '30': 'Does that make tails more likely next?',
 '32': 'Let’s try 4,096 balloons.', '38': 'Work backward from the last slot.',
 '39': 'Pick any remaining slot at random', '40': 'and swap the names in those two slots.',
 '46': 'Could we shuffle in the background?', '61': 'no two entries can share a slot.',
 '73': 'we only need its position in the list.'}
def english_sidecar():
 raw=dest/'en.srt'
 assert sha(raw)=='496ae9ee6d9830bb1cc5bce299ad0480ab43793cb1a719016158e676ccff7a1d'
 lines=raw.read_text('utf8').strip().split('\n\n')
 for i,(row,sub) in enumerate(zip(lines,split(),strict=True),1):
  assert row.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub['en']]
  assert sub['en']==plan['lines'][i-1]['en']
  if str(i) in EN:
   lines[i-1]='\n'.join([*row.splitlines()[:2],EN[str(i)]])
 text='\n\n'.join(lines)+'\n'
 out=qa/'en-checked.srt'
 if not out.exists():out.write_bytes(text.encode('utf8'))
 assert sha(out)=='c35f8f569f923ed2baa3ae70457ec093e83541caf2ebd3c6731daf3f3db09273'
 assert [v.splitlines()[:2] for v in lines]==[v.splitlines()[:2] for v in raw.read_text('utf8').strip().split('\n\n')]
 return out
def stage():
 archived=b/'prior-5e2fd55a7a7689c1-package068.py'
 assert sha(archived)=='5e2fd55a7a7689c1d6e500a4116c747dcf0a67884f7f11c37a348e3e065f8133'
 assert archived.read_text('utf8').split('def stage():')[0]==Path(__file__).read_text('utf8').split('def stage():')[0]
 e.check_inputs();encoded=validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['encodedSha']==sha(qa/'encoded.json') and not check['userApproved']
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 assert len(split())==82 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(10613/60))<.001 and a['frames']==10613 and len(a['checks'])==246
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('B09',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 en=english_sidecar()
 proof(qa/'en-recheck.json',dict(sourcePlan=h,post=sha(en),cues=sorted(map(int,EN)),corrections=EN,tested=82,changedTiming=False,changeSource='5e2fd55a7a7689c1d6e500a4116c747dcf0a67884f7f11c37a348e3e065f8133'))
 check['files']['en.srt']=sha(en)
 folder=O/'068';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (en if name=="en.srt" else dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>블룬스 TD 6 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>'+format(timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+'초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='c5d253d1adbeb6da'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('B09',)}
 assert rec['reviewed']==list(range(1,83))
 assert sha(b/'pilot.json')==read(P/'trials/068.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3790 and len(game['frames'])==1731 and len(set(r['sourcePts'] for r in game['frames']))==1731
 assert sha(P/'rush068.py')==game['impl']
 assert engine['shown']==8882 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['shot']!=z['shot'] or a['sourcePts']<=z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360'
  pts=[r['sourcePts'] for r in game['frames'] if win['first']<=r['frame']<=win['last']]
  assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])
  assert all(b-a ==256 for a,b in zip(pts,pts[1:]))
  assert all(abs((src-pts[0])*60-local*15360)==0 for local,src in enumerate(pts))
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=68,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=10613/60,version='v1 · 동전 한 개로 풍선의 절반 고르기',reviews=summary,holds=[],files=files,frames=10613,unityFrames=8882,unityImages=3790,gameFrames=1731,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=10613,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',englishCorrections=EN,englishProof=sha(qa/'en-recheck.json'),humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/068.json',d);print('Local packet',sha(P/'delivery/068.json'))


def check_master():
 check_inputs()
 assert h=='e01520b5ce400999214557e1ac855d978f22e3a90f66d19614c2af9eb20e7402'
 assert sha(P/'trials/068-assembly-source-v2.json')=='03212050c64609a6a85a59f6d85bf9e714d2b837bef98bbca90ab8b86be72fad'
 assert sha(P/'trials/068-reference-listening.json')=='2781af4468903c1b0b3629d37be4b20feaa4c4211cbcca504cc8efb0d05ac23a'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==734
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/068.json')['sha256'] and len(engine['identicalPilots'])==638
 voice=read(P/'trials/068-voice-gate.json')
 assert voice['reviewed']==list(range(1,83)) and not voice['holds']
 assert rec['rawSamples']==voice['samples']==3598080
 notes=read(P/'trials/068-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 for code,total in [('B09',17)]:
  assert notes['refs']==['B09']
  survey=read(b/'reference-survey.json')[code]
  assert survey['source']==sha(refs/source(code)['local']) and survey['transcript']==sha(Q/'reference/asr'/(code+'.json'))
  assert len(notes['timing'][code])==len(plan['refmap'][code])==total
 assert sha(b/read(P/'trials/068.json')['proof'])==read(P/'trials/068.json')['sha256']
 assert e.key=='c5d253d1adbeb6da'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid068.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='5be92877d0c703846a40816409012b788023c2d4ef129e41e5f37c05c6cfed90'
 assert sha(qa/'listen-24k.wav')==read(qa/'listening-source.json')['pcm']
 assert read(qa/'levels.json')['frames']==10613*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==82
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1731 and len(game['previews'])==88
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['sectionFramesChecked']==sum(a['sideFrames'].values()) and a['sideFrames']=={str(i):cues[i-1]['count'] for i in [c['id'] for c in cues if c['shot'].startswith('D')]}
  assert {r.split('-')[0]for r in a['projectedPixels']}==set(a['sideFrames'])
  assert all(r[1]<13 and r[4]>.94 for r in a['projectedPixels'].values())
  assert a['projectedSamples']==a['sectionFramesChecked']==8882
  gate=a['landmarks']
  from score068 import TICKS,pose
  assert len(gate)==len(a['projectedPixels'])==70 and set(map(int,gate))==set(TICKS)
  for code,mark in gate.items():
   i=int(code)
   tick=TICKS[i];end=pose(i,tick)
   assert mark['frame']==cues[i-1]['start']+cues[i-1]['count']-1 and mark['tick']==tick
   z=mark['measurement']
   assert all(z[k]==end[k] for k in ('view','slots','rank','lit','phase','count','turns','flip'))
   assert set(z['parts'])==set(map(str,range(16)))
   assert all(0<=x<902 and 0<=y<902 and v<17 for x,y,v in z['parts'].values())
  def point(i):return gate[str(i)]['measurement']
  assert point(13)['slots'][5]==0 and point(17)['slots'][5]==16 and point(22)['slots'][-1]==17
  assert [sum(point(i)['lit']) for i in (5,28,41,69,76)]==[8,9,8,8,8]
  assert point(33)['count']==2037 and point(43)['turns']==4085
  assert point(53)['parts']['4'][:2]==point(63)['parts']['4'][:2]
  assert point(67)['rank'][4]==7 and sorted(point(67)['rank'])==list(range(16))
  assert all(a+b==1 for a,b in zip(point(75)['lit'],point(76)['lit']))
  assert point(81)['count']==point(82)['count']==2048
  assert a['motionFrames']==sum(a['sideFrames'].values())
  assert a['colorSamples']==sum(count*len(point(int(code))['parts']) for code,count in a['sideFrames'].items())
  assert all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-timeline['frames']*800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==82 and audit['records'][-1]['frames'][-1]==10613
 assert audit['method']==sha(P/'mix068.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==17 and len(report['sourceWindows'])==6
 assert report['cut']==game['decision'] and notes['fullAudioReviewedByAssistant'] and notes['timing']=={k:[q.split(' · ',1)[1].split(' → ')[0] for q in v]for k,v in plan['refmap'].items()}
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(8767, 9066)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe068.cjs' if mode=='player' else f'probe068-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=275)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'068/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('068/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

if __name__=='__main__':
 if sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-068'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
