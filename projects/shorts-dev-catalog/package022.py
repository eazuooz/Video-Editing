"""Connect a locally verified 022 cut after three recorded comparisons. Preserve prior cuts."""
from verify022 import *
import edit022 as e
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
 assert len(split())==55 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(7473/60))<.001 and a['frames']==7473 and len(a['checks'])==165
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A11',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'022';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>팩토리오 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>124.55초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='6478ced3399d26c4' and not (P/'delivery/022.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A11',)}
 assert rec['reviewed']==list(range(1,35))
 assert sha(b/'pilot.json')==read(P/'trials/022.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==5812 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==1661
 assert sha(P/'rush022.py')==game['impl']
 assert len(engine['changes'])==27 and engine['neighborDuplicates']==0
 assert all(a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert len(engine['hashes'])+len(game['frames'])==timeline['frames']
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=22,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=7473/60,version='v1 · 수레와 자동 운반, 징검다리와 돌 여섯 개',reviews=summary,holds=[],files=files,frames=7473,unityFrames=5812,gameFrames=1661,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/022.json',d);print('Local packet',sha(P/'delivery/022.json'))


def check_master(pins):
 for file,digest in pins.items():assert sha(qa/file)==digest,file
 check_raw()
 doc=read(qa/'validation.json');report=read(qa/'compare.json');monitor=read(qa/'monitor.json')
 assert doc['audio']==monitor['audio']=='694d94d5a7456cd277796a138056a425677943f744be47ffbcccc8e962f49f00' and monitor['monitor']==sha(qa/'monitor.wav')
 assert len(report['referenceMap'])==9 and len(report['sourceWindows'])==5
 assert report['cut']==game['decision'] and monitor['starts']==[round(i*9.9,1) for i in range(13)]
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==monitor['samples'] and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6],strict=True))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==55 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups,strict=True))
 assert all(' '.join(x.splitlines()[2:])==s['ko'] and ' '.join(y.splitlines()[2:])==s['en'] for s,x,y in zip(split(),ko,groups,strict=True))
 return doc,report,monitor



def check_raw():
 assert h==sha(P/'plans/022.json')=='151c6f922e37ed35ebbbe38a525218125271191ea3081372161bbd7756154580'
 assert sha(P/'trials/022-assembly-source.json')=='d6bd044e7ccb096a806397f3b6ac7b8c08f3f46b1a4686150447b1d9a5794f65'
 assert rec['voiceGate']==sha(P/'trials/022-voice-gate.json')=='a15d50c3a75a7853c2d769d13db9b06bdfb1bd52266aaada37af08718f5afb39'
 proof=read(P/'trials/022-voice-gate.json')
 assert proof['audit']==rec['blindSha']==engine['inputs']['voiceReview']==sha(blind/'audit.json')
 assert proof['reviewed']==list(range(1,35)) and not proof['holds'] and list(map(len,proof['retakes']))==[13,3,1]
 assert len(proof['endReplay']['ids'])==16 and rec['rawSamples']==2814720
 assert sha(b/'reference-survey.json')==read(P/'trials/022-game.json')['reference']
 notes=read(P/'trials/022-source-notes.json')
 assert notes['proof']==read(b/'reference-survey.json')['A11']
 assert notes['proof']['transcript']==sha(Q/'reference/asr/A11.json') and len(notes['order'])==9
 assert sha(b/read(P/'trials/022.json')['proof'])==read(P/'trials/022.json')['sha256']
 assert engine['sheetSha']==sha((b/rec['capture']['path']).with_suffix('.jpg'))
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert sha(P/'film022.py')=='2d04cf5ea926d0ed3655541571a07879bc3e57c02738240aba6002bf0acb2421'
 assert sha(P/'align022.py')=='078973f21cd40d754d71c5b8c0cfe36ed44334dc0829a3f0a868c5a9569093db'
 for grp in [engine,retake]:
  assert all(sha(Path(grp['folder'])/f)==digest for f,digest in grp['hashes'].items())
  assert grp['neighborDuplicates']==0
 assert len(retake['hashes'])==sum(c['count']for c in cues if c['id'] in (13,14,29))==589
 assert not game['decision']['originalAudio'] and game['decision']['originalSpeed']
 assert game['sheetSha']==sha((b/rec['panels']['path']).with_suffix('.jpg'))
 assert all(sha(Path(game['base'])/row['file'])==row['sha256'] for row in game['frames'])
 assert read(qa/'subtitles.json')==split()
 assert sha(b/game['cut']['baseReceipt'])==game['cut']['baseSha'] and sha(P/'settle022.py')==game['cut']['driver']
 for name in plan['gameShots']:
  seq=[x['sourcePts']for x in game['frames']if x['shot']==name]
  assert seq and all(z-a==256 for a,z in zip(seq,seq[1:]))
 assert game['cut']['changedSourcePts']['12'][0]==7350528
 events=read(qa/'events.json')
 assert events['impl']==sha(P/'keyframes022.py') and events['sha256']==sha(qa/'events.jpg') and events['source']==sha(dest/'captioned.mp4')
 assert events['cover']==sha(qa/'cover-small.png')
 final=read(qa/'levels.json')['final']
 assert final['input_tp']=='-1.54' and final['input_i']=='-16.46'
def run():
 pins={'captioned-audit.json': '90f0d3171b16c9a8db5ec45a7fd96ea92d7b40528d43e22f9d3b760298ae7056', 'clean-audit.json': 'd27b2588a54716b6b6a28dfb672d51e90d09c6007a89c25b0f945ee9d7772fe8', 'compare.json': '8a4e05636e72245dd7505b92501ea932e2646799badcb2ee43bb746f23eeda0b', 'encoded.json': '366d4c6c517b906f24c3acb6391fdd4cda43c6a4d78b2fae8ddf268d2a51de0d', 'events.json': '4901181263c10a604f3ab991e935097117a24a08f974444fcd08399124921f7a', 'levels.json': 'c4a0a1ebebe46867a5e22f3351c43bcc47dbd9490f26a16d0237f922b2481b6f', 'monitor.json': 'a7949f22f91c2754c60bc8ef73c17b9ca60e938d4524f36d502afabfbb025624', 'subtitles.json': '65c9f36014a5481272ac7c3371a3f2010aaaeacd44b48c466a9ae95fc6c9ca46', 'validation.json': '073f21ce3a8b52bf6ce4a7d8bb676049264b59660dc7284f9baa962989afcdf0', 'proof.jpg': '1ef4321210bb880d0ef2e1cba6389e5a35c2f7fa522b7df3f67275c096dcd7bf'}
 doc,report,monitor=check_master(pins)
 validation=pins['validation.json']
 moves=[json.loads(row)for row in (W/timeline['score']).read_text('utf8').splitlines()]
 aligned=[json.loads(row)for row in (W/('score-'+retake['inputs']['score'][:20]+'.csv')).read_text('utf8').splitlines()]
 for i,n,old,new in [(14,2,119,12),(29,6,136,66)]:
  assert [next(r['local']for r in data if r['cue']==i and r['state'][1]==n)for data in (moves,aligned)]==[old,new]
 assert all(s['state'][2::4]==[0,3] for s in aligned if s['cue']==29 and s['local']>=66)
 shots={str(n):sha(qa/f'encoded-{n}.png')for n in [2518,2850,3656,3911,4896,6144,6389,7026,7198,7372]}
 stages=[
  dict(sources=[pins['compare.json'],sha(P/'trials/022-source-notes.json'),sha(P/'trials/022-game.json'),rec['capture']['sha256'],sha(P/'align022.py')],
   observations='원본은 첫 보상에서 다음 반복으로 넘어간 뒤 선택권과 작은 결산을 보여 준다. 채굴만으로는 선택과 중간 보상이 보이지 않았다. 초벌 촬영에서 두 번째 돌이 쌓이는 순간과 여섯 개를 옮긴 뒤 멈추는 순간이 말보다 늦었다.',
   actions='손으로 캐는 모습부터 상자 수량이 느는 장면까지 이어 붙였다. 두 일꾼에게 같은 길을 주고 수레와 자동화를 차례로 보여 줬다. 배 한 척을 목표로 두 경로를 열고 같은 횟수로 운반해도 다리가 다르게 보이게 했다. 대사 13·14·29번은 Unity에서 589장만 다시 촬영해 같은 길이로 교체했다.',
   recheck='참고작의 아홉 구간과 새 대사 34개를 대조했다. 2819번의 돌 한 개가 2820번에서 두 개가 된다. 6142번에서 여섯 번째 돌과 세 번째 다리 조각이 함께 보이고 반대편은 비어 있다. 출구에 상자를 놓은 뒤 첫 칸은 7125번에 1, 7330번에 2, 7455번에 3이다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],retake=retake['inputs'],engineNotes=rec['sourceChecks']),
  dict(sources=[rec['blindSha'],rec['voiceGate'],pins['monitor.json'],pins['levels.json'],pins['subtitles.json']],
   observations='상자와 발판의 발음이 흐리거나 겹쳤고, 발판을 놓는 22번 후반이 작아졌다. 수량을 읽는 부분은 인식기가 숫자로 표기했다.',
   actions='원음 34개를 듣고 13개, 3개, 1개를 차례로 교체했다. 남은 경고 16곳을 따로 들었다. 단어 시작 시각 21곳에서 두 언어 자막을 함께 나누고 새 촬영의 수량 변화에 맞춰 짧은 효과음을 넣었다.',
   recheck='디코딩한 믹스를 13구간으로 나눠 처음부터 끝까지 들었다. 가공 장치와 발판 다섯 개가 구분되고, 경로를 막는 질문 다음에 반주만 잠깐 들린다. 여섯 개, 세 칸과 두 칸이 분명하며 마지막 생겨요까지 들린다. 통합 −16.46 LUFS, 최대 −1.54 dBTP다. 두 판본을 디코딩한 소리가 같다.',
   listenedStarts=monitor['starts'],maxSeconds=10,decodedAudio=doc['audio'],monitorCopy=monitor['monitor']),
  dict(sources=[validation,doc['captioned'],doc['clean'],pins['events.json'],pins['proof.jpg'],rec['panels']['sha256']],
   observations='처음에는 석탄 창 오른쪽에 설명창 일부가 잘렸다. 용광로가 가로로 52픽셀 움직이고 상자 수량은 작아서 읽기 어려웠다.',
   actions='연료 장면만 원속도 그대로 23프레임 앞에서 시작해 가운데로 옮겼다. 용광로를 추적하고 출구는 다른 색으로 표시했다. 상자의 첫 칸은 같은 프레임을 확대하고 가공 장치 문장의 줄바꿈을 바로잡았다.',
   recheck='Unity 5,812장과 게임 1,661장을 합쳐 124.55초다. 두 판본 각 7,473장을 디코딩하고 165개 지점씩 글자와 구도를 확인했다. 폭 375픽셀에서 연료 창, 상자, 용광로, 출구, 발판, 여섯 돌, 다리 세 칸과 실제 게임 표지를 대조했다. 두 언어 자막 55구간, 설명 끝 음악 크레딧과 로컬 파일을 검사했다.',
   reducedSamples=shots,sourceCut=report['cut'])]
 release_local(validation,stages)
if __name__=='__main__':
 with reserve('release-local-022'):run()
