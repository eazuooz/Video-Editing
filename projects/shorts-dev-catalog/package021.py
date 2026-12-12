"""Connect a locally verified 021 cut after three recorded comparisons. Preserve prior cuts."""
from verify021 import *
import edit021 as e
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
 assert len(split())==58 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8052/60))<.001 and a['frames']==8052 and len(a['checks'])==174
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A10',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'021';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>에이지 오브 엠파이어 2 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>134.20초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='455c075a00ec7a59' and not (P/'delivery/021.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A10',)}
 assert rec['listenedRaw']==list(range(1,37))
 assert sha(b/'pilot.json')==read(P/'trials/021.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==6433 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==1619
 assert sha(P/'rush021.py')==game['impl']
 assert len(engine['changes'])==28 and engine['neighborDuplicates']==0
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
 d=dict(n=21,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8052/60,version='v1 · 열쇠 한 개와 일꾼 이백 명으로 보는 록스텝',reviews=summary,holds=[],files=files,frames=8052,unityFrames=6433,gameFrames=1619,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/021.json',d);print('Local packet',sha(P/'delivery/021.json'))


def check_master(pins):
 for file,digest in pins.items():assert sha(qa/file)==digest,file
 check_raw()
 doc=read(qa/'validation.json');report=read(qa/'compare.json');monitor=read(qa/'monitor.json')
 assert doc['audio']==monitor['audio']=='70617217e978c65f84092c2e418c2bb233166ad39cefd4e7105a862961fb85c0' and monitor['monitor']==sha(qa/'monitor.wav')
 assert len(report['referenceMap'])==12 and len(report['sourceWindows'])==4
 assert report['cut']==game['decision'] and monitor['starts']==[round(i*9.9,1) for i in range(14)]
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==monitor['samples'] and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6],strict=True))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==58 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups,strict=True))
 assert all(' '.join(x.splitlines()[2:])==s['ko'] and ' '.join(y.splitlines()[2:])==s['en'] for s,x,y in zip(split(),ko,groups,strict=True))
 return doc,report,monitor


def check_raw():
 assert sha(P/'plans/021.json')==h=='41204fd5296d0ee7a44ce0de4cc5f21738bb8b134436b08ad986dc1bb118d103'
 assert sha(P/'trials/021-assembly.json')=='100ad90ba8af99c0962d520cbf58844bfc72c136b81714c7467902a8105314b7'
 assert sha(P/'trials/021-speech.json')=='8500cc7ecb055f52f69f12de2067637759554640f39c79874c06011439377cb5'
 assert sha(b/'reference-survey.json')==read(P/'trials/021-game.json')['reference']
 assert read(P/'trials/021-input.json')['media']==read(b/'reference-survey.json')['A10']['source']
 assert sha(b/'pilot.json')=='dc5300924231c9aade25c6a869f01feb74d24f51c86b9fc46e1d5a9f80d47687'
 assert sha(b/read(P/'trials/021.json')['proof'])=='8f5d6cbb23cf10ffbd654f5e4d463bf84f355901b23f88bf7e599b645d28e9f5'
 assert sha(blind/'reviewed-voice.json')=='cb8c0b191f55d0d0172c94aac3292b0351d600e8a4c67da4c2c6e264612877e0'
 assert rec['blindSha']==engine['inputs']['voiceReview']=='b90a5ecbad02d2658718958ec1df7e580865f09339f65ae4877892f594b1019e'
 assert rec['retakesListened'] and list(map(len,rec['retakes']))==[18,6,2] and rec['rawSamples']==3037440
 assert len(rec['wordEdges'])==22 and set(rec['prefixes'])=={'14','27','29'}
 assert engine['sheetSha']==sha((b/rec['capture']['path']).with_suffix('.jpg'))
 assert sha(P/'film021.py')=='ac7412f697b3794ee561e7ba46a3c1aae2aa083fc7c96d619e327054b554440e'
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert engine['inputs']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert all(sha(Path(engine['folder'])/file)==dig for file,dig in engine['hashes'].items())
 assert not game['publicApproved'] and not game['decision']['originalAudio']
 assert game['sheetSha']==sha((b/rec['panels']['path']).with_suffix('.jpg'))
 assert all(sha(Path(game['base'])/row['file'])==row['sha256'] for row in game['frames'])
 assert read(qa/'subtitles.json')==split()
 assert sha(b/rec['capture']['path'])=='1aa9d486eaca9596d64231d7cebe95180d7e887468a45b58815f31a14a847ce5'
 assert sha(b/rec['panels']['path'])=='f31e5a73f359f8f4d2833f94abe9504805327e4752bc3692c61ba9dbe8723799'
 assert sha(b/game['cut']['baseReceipt'])==game['cut']['baseSha'] and sha(P/'settle021.py')==game['cut']['driver']
 assert game['decision']['openingJoinFrame']==358 and game['decision']['originalSpeed']
 opening=[r['sourcePts']for r in game['frames'] if r['shot']=='G1']
 assert [i for i,(a,z) in enumerate(zip(opening,opening[1:]),1) if z-a!=256]==[358] and opening[358]-opening[357]==25*256
 final=read(qa/'levels.json')['final']
 assert final['input_tp']=='-1.74' and final['input_i']=='-16.46'

def run():
 pins={'compare.json':'419223b06280887c24d3241adc540fa78415048233076e06a6b17ebbbd046cb1',
       'encoded.json':'81cb404d09e74ae00165df4e609e30a7b5896f0f3098c8e9d8758bac7b6d57c3',
       'levels.json':'a656b42d6bae2a58898e453cb9549eefdaf84cbc6d36eb24440cf6cd44c5cbf0',
       'monitor.json':'28dcef095d6f63124157233f3b938519dc9fdf480e9828f0302e658b335f0c81',
       'proof.jpg':'23ea5530422d16c5ff119fc1479c9a497f47e1afddbdd3903634d4bedbf6eab7',
       'subtitles.json':'92c072d1237bfdec1679188b7618f2d4c0f6ba6f1ad00317a0752f12b479a7b8',
       'validation.json':'e536d3ad3a35a7423547d401bd331d563a1c80317c204bea4b1d6b7747ddda86'}
 doc,report,monitor=check_master(pins)
 validation=pins['validation.json']
 moves=[json.loads(row) for row in (W/timeline['score']).read_text('utf8').splitlines()]
 held=[row for row in moves if row['cue']==33 and not row['state'][0]]
 assert held and {row['state'][5] for row in held}=={2}
 assert all([a['x'] for a in row['actors']]==[-3.1,-3.1] for row in held)
 assert any(row['local']+cues[32]['start']==7092 for row in held)
 assert all(a['x']>-3.1 for a in moves[cues[32]['unityStart']+200]['actors'])
 shots={str(n):sha(qa/f'encoded-{n}.png') for n in (107,1206,2388,3335,4828,6053,6193,6289,7015,7172)}
 shots['7092']=sha(qa/'hold-7092.png')
 stages=[
 dict(sources=[sha(P/'trials/021-input.json'),sha(b/'reference-survey.json'),pins['compare.json'],sha(b/'pilot.json'),rec['capture']['sha256'],rec['panels']['sha256'],engine['trace']],
  observations='A10은 아이템을 얻었다는 보고를 믿을 때의 문제에서 시작한다. 자동차의 예측과 보정, 여러 유닛의 이동, 무작위 결과가 달라질 위험과 게임마다 다른 선택이 이어진다. 첫 부두 시험에서 이동 방향과 상자에 가려진 수량이 모호했다.',
  actions='일꾼의 걸음을 다 보내야 할지 먼저 묻고 열쇠 하나를 두고 경쟁하는 배달부를 보여 줬다. 닫힌 문으로 되돌린 뒤 나중 입력만 다시 적용했다. 보상을 바꾼 새소리의 숫자표를 분리했다. 결정판 플레이와 초기작의 두 차례 지연 사례를 자막과 설명에서 구별했다.',
  recheck='원본 12구간을 새 대사 36개와 대조했다. 두 화면의 출발 차이는 12프레임이다. 각 200명이 함께 걷고, 보상 두 개와 한 개가 되감은 뒤 두 개씩으로 바뀐다. 7092번 프레임에서는 공통 차례 2에서 두 줄 모두 멈추고 7172번에서는 함께 출발했다.',
  comparison=report['referenceMap'],gameWindows=report['sourceWindows'],engineNotes=rec['engineReview']),
 dict(sources=[rec['blindSha'],pins['levels.json'],pins['monitor.json'],sha(P/'trials/021-speech.json')],
  observations='첫 녹음에서 2번에 클리핑이 있었고 32번은 차례를 말하다 끊겼다. 19번 위치와 21번 부두는 잘못 들릴 여지가 있었다. 29번의 받죠를 인식기가 봤죠로 적었다.',
  actions='원음 36개를 듣고 세 차례에 걸쳐 각각 18개, 6개, 2개를 교체했다. 좌표와 선착장으로 표현을 바꿨다. 29번은 원래 인식 기록을 남기고 들리는 대로 받죠로 자막을 달았다. 실제 단어 시작 22곳에서 나눠 되감기와 숫자 변화에 맞췄다.',
  recheck='최종 스테레오를 디코딩한 모니터용 모노 음원을 14구간으로 나눠 끝까지 들었다. 19번의 작은 어미에서도 좌표와 늘겠죠가 들린다. 29번의 숫자 일과 받죠, 32번 차례와 록스텝이 끊기지 않는다. 통합 −16.46 LUFS, 최대 −1.74 dBTP다. 두 판본을 디코딩한 오디오는 믹스 파일과 일치한다.',
  listenedStarts=monitor['starts'],maxSeconds=10,decodedAudio=doc['audio']),
 dict(sources=[validation,doc['captioned'],doc['clean'],doc['encodedSha'],pins['proof.jpg'],pins['subtitles.json'],game['cut']['baseSha']],
  observations='도입부에 정찰 장면이 짧게 끼고 게임 이름과 숫자가 다른 줄에 있었다. 위와 아래의 출발 차이를 움직임만으로 읽기 어려웠다.',
  actions='도입을 27프레임 늦추고 358번에서 정찰 장면 24프레임을 건너뛰었다. 나머지는 원속도를 유지했다. 게임명 줄바꿈과 일꾼 표식, 시차 막대를 조정했다. 시작하기 전의 숫자를 시작 전으로 표시했다.',
  recheck='실제 게임 1,619장과 Unity 6,433장을 합쳐 134.20초다. 두 판본 각 8,052장을 디코딩하고 174개 지점씩 구도와 글자를 대조했다. 375픽셀 표본에서 이름과 열쇠, 시차, 보상 수와 대기 표시를 확인했다. 두 언어 자막 58구간과 표지, 음악 크레딧, 파일과 로컬 링크를 확인했다. 실시간 재생과 사용자 검수는 별도다.',
  reducedSamples=shots,sourceCut=report['cut'])]
 release_local(validation,stages)
if __name__=='__main__':run()
