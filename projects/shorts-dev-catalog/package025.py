"""Connect a locally verified 025 cut after three recorded comparisons. Preserve prior cuts."""
from verify025 import *
import edit025 as e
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
 assert len(split())==38 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(5203/60))<.001 and a['frames']==5203 and len(a['checks'])==114
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A14',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'025';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>심즈 4 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>86.717초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='6b9737ccac114bd6'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A14',)}
 assert rec['reviewed']==list(range(1,28))
 assert sha(b/'pilot.json')==read(P/'trials/025.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==1061 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==491
 assert sha(P/'rush025.py')==game['impl']
 assert engine['shown']==4712 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360' and win['lastPts']-win['firstPts']==256*(win['last']-win['first'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=25,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=5203/60,version='v1 · 구두의 높이와 다리 비율, 앉기와 걷기 비교',reviews=summary,holds=[],files=files,frames=5203,unityFrames=4712,unityImages=1061,gameFrames=491,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=5203,dropped=read(qa/'player-playback.json')['dropped'],browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/025.json',d);print('Local packet',sha(P/'delivery/025.json'))


def check_master():
 check_inputs()
 assert h=='142513bb843311349c6b4e79dc93627a7bb6b1da29046164d92f9de84f78fe96'
 assert sha(P/'trials/025-assembly-source.json')=='b5d7e1589a1ae69ec69bd558ddc43abd23f780441faf67fe8bfad2b4dc8529d9'
 assert sha(P/'trials/025-reference-listening.json')=='b0e5ae02be6442c5d6662bead09b1d2d090ba99ed4e80f4ce56e8789c8ccf09c'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==57
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']==read(P/'trials/025.json')['sha256'] and len(engine['identicalPilots'])==29
 voice=read(P/'trials/025-voice-gate.json')
 assert voice['reviewed']==list(range(1,28)) and not voice['holds']
 assert rec['rawSamples']==1946880 and [len(x['ids']) for x in voice['retakes']]==[9,2]
 notes=read(P/'trials/025-reference-listening.json')
 assert notes['survey']==sha(b/'reference-survey.json')
 assert notes['input']['transcript']==sha(Q/'reference/asr/A14.json')
 assert len(notes['order'])==len(plan['refmap']['A14'])==11
 assert sha(b/read(P/'trials/025.json')['proof'])==read(P/'trials/025.json')['sha256']
 assert e.key=='6b9737ccac114bd6'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid025.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='2ca7ca32e533f78ef63d2da17d4013409743fddc92a8bec98e8130d38681bb46'
 assert sha(qa/'listen-24k.wav')=='7f91a26206004a012e4a2f9144230602b427701a8aab9289ff09755bf1ad8e8f'
 assert read(qa/'levels.json')['frames']==5203*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==38
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==491 and len(game['previews'])==19
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['handCuesChecked']==324 and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-4162400<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==27 and audit['records'][-1]['frames'][-1]==5203
 assert audit['method']==sha(P/'mix025.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==11 and len(report['sourceWindows'])==2
 assert report['cut']==game['decision'] and len(notes['audio']['intervals'])==7
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(4943,5202)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe025.cjs' if mode=='player' else f'probe025-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=195)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'025/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('025/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

def run():
 report=check_master()
 pins={
  'validation.json':'cfc0bd4003a8ac3a90c6ce46b452d644f146c6c5391fb4bd42a51a7832ebdf78',
  'mix-readback/audit.json':'d698290eea707d51a04e6ebb624f3138a97f30bbfaf4d04b5f426ae07102c5c1',
  'compare.json':'a74bcd49fd2ee33d502f8bd1d7c3f62352e4d4e7cac7e28c209d0e1c6b751c34',
  'levels.json':'027d1500176c5019735b02ffc10f58554edb51825539a5b7f4310c44d126dfee',
  'subtitles.json':'908606070df067faac8ea58f0dd3e88bc48082d7ddeb70f6f572814ce63643af',
  'compare.jpg':'692a4ea1cd89197aab88252637a9969dd7560d27f1015dc2655b0889d86766c9'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/025-viewer-check.json'
 assert sha(viewer)=='258a2f36ea16c9bae327f9f5e8f1d5207612ecfdf905e5a4d9e9c7adbc48ff07'
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='76d26cabf6041d5185524ec6cf602d4932deaa5f3aa6dfe8824651c203754d49'
 assert doc['files']['clean.mp4']=='5d64213d3764ec0ccb9e0a168e336ad494425eade7fcfbb62f7db221ab3e422f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('025-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5,14,18,19,26]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='c03b6f6750b451a569eaf1f4b28bef95cf7b2db94fd4714982992f0af8a39455'
 assert player['ended'] and player['decoded']==5203
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['callbacks']==5198 and player['dropped']==5
 shots={f.name:sha(f) for f in (qa/f'encoded-{n}.png' for n in (172,1541,2819,3713,4449,4786,5113))}
 for name in shots:
  with Image.open(qa/name)as im:assert im.width==375
 scores=dict(comprehension=24,visualEvidence=18,direction=13,continuity=14,demonstration=10,accuracy=9,audioCaptions=4)
 policy=read(R/'shared/publishing/video-production-control.json')['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/025-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='심즈 4에서 신발을 고를 때 인물도 돌아선다. 머리 위치만 비교하면 자세 변화와 키 변화를 구별하기 어렵다.',
   actions='실제 신발을 먼저 짚고 Unity에서 운동화로 앉는 자세를 기준으로 삼았다. 구두가 바닥에 들어가는 문제를 앞당기고, 발에 맞춰 몸을 들었을 때 의자와 손잡이를 차례로 보여 준다.',
   recheck='참고작 11구간을 대사 27개에 대응시켰다. 25.68초에 좌판과 틈이 보인다. 32.73초에 손만 돌아오고 35.02초에 엉덩이는 떠 있다. 마지막에는 같은 옷의 인물로 돌아와 다리 비율이 바뀔 수 있다고 답한다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json']],
   observations='처음에는 손이 겹쳤고 긴 보폭에서 발이 떠도 알아보기 어려웠다. 초기 두 발화는 다른 말처럼 들렸고 여러 대사 후반에 음량이 줄었다.',
   actions='손바닥 접촉면을 기준으로 원을 잡았다. 앞코와 표시를 두 배, 발과 바닥 사이를 세 배로 확대했다. 발화 9곳을 바꾸고 그 뒤 4번과 13번만 다시 녹음했다.',
   recheck='47초에 반지름 3cm인 두 원이 닿지 않는다. 74초에는 발끝이 약 1.77cm 모자란다. 발끝을 먼저 맞춰도 보폭이 길면 발이 뜨지만 보폭을 줄이면 붙는다. 숫자와 어미 표기, 구두 인식 차이를 다시 확인했다.',
   listenedStarts=list(range(0,81,10)),maxSeconds=10,recheckedStarts=[56,67,77],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='완성본의 24kHz 모노 사본을 나눠 전부 들었다. 발화 활성 구간은 −20.17~−16.70 dBFS다. 다시 구두를 보세요의 구두가 들린다. 인식 결과 부두는 별도로 남겼다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='정강이가 짧아지는 도중에 36cm가 보이면서 최종 34cm와 혼동할 여지가 있었다.',
   actions='무릎과 발목 사이에 시작과 끝의 두 수치를 함께 표시했다. 신발을 강조한 실제 게임 화면을 표지로 골랐다.',
   recheck='375픽셀에서 무릎과 발목, 42→34cm 표시, 자막을 한눈에 볼 수 있다. 두 파일을 각각 5,203프레임 디코딩하고 114지점씩 대조했다. 한영 자막 각 38개, 제목과 설명 끝 음악 표기를 확인했다. 두 파일의 소리가 일치하고 −16.62 LUFS, −1.99 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations='브라우저의 전 구간 1배속 자동 재생은 음소거로 확인했다. 개별 페이지의 Chrome 표시에서 5프레임이 빠졌다. 원본 파일에는 5,203프레임이 모두 있다. 화면은 표본을 검토하고 소리는 따로 나눠 들었다. 사람의 실시간 연속 시청, 공개 이용 확인과 게시 승인은 별도다.')]
 release_local(validation,stages)

if __name__=='__main__':
 if len(sys.argv)==1:
  with reserve('release-local-025'):run()
 elif sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-025'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
