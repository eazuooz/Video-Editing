"""Connect a locally verified 023 cut after three recorded comparisons. Preserve prior cuts."""
from verify023 import *
import edit023 as e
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
 assert len(split())==56 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(7451/60))<.001 and a['frames']==7451 and len(a['checks'])==168
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A12',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'023';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>트랙매니아 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>124.183초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='402368e6a1d194cd'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A12',)}
 assert rec['reviewed']==list(range(1,36))
 assert sha(b/'pilot.json')==read(P/'trials/023.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==6580 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==1529
 assert sha(P/'rush023.py')==game['impl']
 assert engine['shown']==5922 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=23,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=7451/60,version='v1 · 두 화각과 통과 시계, 도로 줄무늬 추적과 속도계 가리기',reviews=summary,holds=[],files=files,frames=7451,unityFrames=5922,unityImages=6580,gameFrames=1529,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=7451,dropped=0,browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/023.json',d);print('Local packet',sha(P/'delivery/023.json'))


def check_master():
 check_inputs()
 assert h=='678f4c8144947d80a8b577a13fa320e7d22ac698e03b38fbe983225c722d41d3'
 assert sha(P/'trials/023-assembly-source.json')=='ecf4e201878c24b7738cd40fa64cac3c9e23d25ff852a5785c8aad28da54049c'
 assert sha(P/'trials/023-source-notes.json')=='1df94de661a3fce715c16494758d9d42f9f00904d56510b257f3a8075736241c'
 assert rec['viewerReview']==sha(P/'trials/023-viewer-check.json')
 voice=read(P/'trials/023-voice-gate.json')
 assert voice['reviewed']==list(range(1,36)) and not voice['holds']
 assert rec['rawSamples']==2807040 and list(map(len,voice['retakes']))==[9,2]
 notes=read(P/'trials/023-source-notes.json')
 assert notes['proof']==read(b/'reference-survey.json')['A12']
 assert notes['proof']['transcript']==sha(Q/'reference/asr/A12.json')
 assert [x['intent'] for x in notes['order']]==plan['refmap']['A12']
 assert sha(b/read(P/'trials/023.json')['proof'])==read(P/'trials/023.json')['sha256']
 assert e.key=='402368e6a1d194cd'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid023.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='568e2edd9a66365413bd7e33928042104adb0ae8292c15d0554d1793c29cf8e6'
 assert sha(qa/'listen-24k.wav')=='d4ebe6bb8954ea521c9ea76f582fd0ffbdaf54ac047260dd861c2cc55eb1eae3'
 assert read(qa/'levels.json')['frames']==7451*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==56
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1529 and len(game['previews'])==55
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['readoutMasked']==239 and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-5960800<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==35 and audit['records'][-1]['frames'][-1]==7451
 assert audit['method']==sha(P/'mix023.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==9 and len(report['sourceWindows'])==4
 assert report['cut']==game['decision'] and len(notes['sound']['starts'])==8
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(6929,7450)
 return report

def playback(mode):
 assert mode in ('player','board')
 path=qa/(mode+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(P/'probe023.cjs'),str(D),mode],check=True,timeout=195)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'023/captioned.mp4') and doc['method']==sha(P/'probe023.cjs')
 assert doc['source']==sha(O/('023/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

def run():
 report=check_master()
 pins={
  'validation.json':'5adc430974de1b2aea1a6c200f0ddb6da75d99ef91786ac595df962bce946f8c',
  'mix-readback/audit.json':'b6ee0b3a1dbe8991bb3a4921e01f28340d613b27a2e8ab85d04db60f9a7d21b1',
  'compare.json':'d35a769af7a148b9962f38e7516c2d79e9639f7368c0940b97f57b6f7f8006dc',
  'levels.json':'8b9596dcab1771e1ff78fe5f10c500c62fb32363e7ffe90744216672b916afc2',
  'subtitles.json':'5d2e4682d16442378ea9c0ff302de57df749f60199fe28ae674a49284ec8f627',
  'focus.jpg':'3fcbb4347c216e98129e59a113b08885843a55fea7f08cfc3a9e141678492d4b'}
 for name,value in pins.items():assert sha(qa/name)==value
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='9437199d06c67cc3a9452d30795d51666ba187fd0ce97905d09f918799ba584f'
 assert doc['files']['clean.mp4']=='5fbdebed5e58bd6eb64df538f1892e1b3bccd2536e91c45eccbe8b55931de6bc'
 a=read(qa/'mix-readback/audit.json')
 assert a['manifest']==sha(P/'voice-settings'/('023-final-'+key+'.json'))
 assert [i for i,r in enumerate(a['records'],1)if not r['same']]==[5,7,12,23,24,27,29]
 for r in a['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert player['ended'] and player['decoded']==7451 and player['dropped']==0
 assert sha(qa/'player-playback.json')=='f4a9fc3a3f2537cb186fe0f0a6d2636717e761d904803ff7b039cf0abbf11d13'
 shots={f.name:sha(f) for f in (qa/f'encoded-{n}.png' for n in (654,1852,5089,7365))}
 for name in shots:
  with Image.open(qa/name)as im:assert im.width==375
 scores=dict(comprehension=24,visualEvidence=19,direction=13,continuity=14,demonstration=10,accuracy=10,audioCaptions=4)
 policy=read(R/'shared/publishing/video-production-control.json')['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/023-source-notes.json'),sha(b/'reference-survey.json'),rec['viewerReview'],rec['panels']['sha256'],pins['compare.json']],
   observations='첫 차만 따라가면 화면에 오래 머물러서 빠른지 알기 어렵다. 실제 게임에서는 속도도 변하므로 시야각만으로 차가 더 빨리 달린다고 오해할 수 있다.',
   actions='첫 주행에서 차와 길가를 번갈아 보게 했다. Unity에서는 같은 도로를 시속 72km로 달리고 10m마다 문을 통과한다. 시야각만 38도와 75도로 나눴다. 거리, 출발 시각, 노출 시간과 관찰 위치는 이어지는 실험에서 따로 바꿨다.',
   recheck='참고작의 아홉 구간과 발화 35개를 대조했다. 가까운 기둥은 먼 문보다 빨리 화면 밖으로 밀려난다. 마지막에는 다시 실제 도로로 돌아와 속도계를 가리고 길가에서 같은 단서를 찾는다. 숫자가 고정된 것은 자체 실험뿐이다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['focus.jpg']],
   observations='시험 구도에서는 위쪽 차가 너무 커서 먼 문이 잘 보이지 않았다. 23번 대사의 시작과 31번 뒷부분의 음량도 확인이 필요했다. 한 장에 번지는 줄무늬와 세 자리에 남는 잔상은 구분해야 한다.',
   actions='보이는 도로를 넓히고 위아래의 통과 수와 시각을 함께 표시했다. 기둥과 줄무늬를 따라가는 원을 붙였다. 15장씩 보여 주는 두 화면에서 노출만 바꾼 뒤 옆에서 과거 위치 세 곳을 따로 보였다. 9개를 보수하고 이어서 23·31만 다시 녹음했다.',
   recheck='620·621·622번 프레임에서 두 시계와 문 개수가 함께 2.48초 4개, 2.50초 5개, 2.52초 5개로 변한다. 23번은 여기서부터, 31번은 질문 끝까지 들린다. 29번은 3.48초의 이렇게부터 한영 자막을 함께 나눴다. 숫자 표기 5·7·24, 조사 12·23·29, 움직인과 움직임 27은 인식 차이를 보존했다. 27번은 방향으로 번지는 모션 블러라는 설명이 들린다.',
   listenedStarts=list(range(0,121,10)),maxSeconds=10,recheckedStarts=[6,73,86.5,94.4,101,114.18],
   autoReadbackMismatches=[5,7,12,23,24,27,29],decodedAudio=doc['audio'],monitorCopy=a['copy'],
   listening='혼합음 전체를 24kHz 모노 사본으로 나눠 청취했다. 음성 구간의 평균 제곱근은 발화별 −20.34~−16.52 dBFS다. 자동 인식만으로 발음을 확정하지 않았다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json')],
   observations='속도계가 마지막에도 보이면 숫자를 보고 답하게 된다. 폭이 좁을 때 차와 기둥이 잘리거나 글자에 가리면 시선 비교가 어렵다.',
   actions='마지막 239프레임의 숫자만 가렸다. 처음에는 차, 시연에서는 문과 도로, 마지막에는 빨간 줄과 흰 줄이 남는지 확인했다. 실제 주행 표지는 7070번에서 골랐다.',
   recheck='두 영상 각각 7,451프레임을 디코딩하고 168지점씩 대조했다. 숫자를 가린 구간도 두 판본 전부 검사했다. 폭 375픽셀에서 문 6개, 아래쪽 기둥, 길가 줄무늬, 마지막 물음표와 자막 간격을 확인했다. 56개 한영 자막과 제목, 설명 끝 음악 표기를 대조했다. 소리는 두 판본이 같고 −16.55 LUFS, −1.83 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations='검수용 브라우저의 전 구간 1배속 자동 재생과 화면 표본, 별도 분할 청취를 구분했다. 사람이 전 구간을 연속 시청한 기록은 없다. 공개 허가와 게시 승인은 별도다.')]
 release_local(validation,stages)

if __name__=='__main__':
 if len(sys.argv)==1:
  with reserve('release-local-023'):run()
 elif sys.argv[1:] in (['player'],['board']):
  with reserve('review-023'):playback(sys.argv[1])
 else:raise SystemExit('Expected player or board')
