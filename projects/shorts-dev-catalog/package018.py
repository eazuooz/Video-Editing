"""Connect a locally verified 018 cut after three recorded comparisons. Preserve prior cuts."""
from verify018 import *
import edit018 as e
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
 assert len(split())==49 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(P/'trials/018-source-notes.json')['gameCandidate']
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(6958/60))<.001 and a['frames']==6958 and len(a['checks'])==147
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and source('A07')['url'] in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'018';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>플래닛 주 2 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>115.97초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='8b8442898c8c3a11' and not (P/'delivery/018.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']==sha(refs/source('A07')['local'])
 assert rec['listenedRaw']==list(range(1,32))
 assert sha(b/'pilot.json')==read(P/'trials/018.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==6192 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==766
 assert sha(P/'zoo018.py')==game['impl']
 assert len(engine['changes'])==19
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
 d=dict(n=18,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=6958/60,version='v1 · 백 명이 공유하는 길 안내',reviews=summary,holds=[],files=files,frames=6958,unityFrames=6192,gameFrames=766,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/018.json',d);print('Local packet',sha(P/'delivery/018.json'))
def run():
 validation='a30ffdd7087fc1514a4a496b22064c530d589ea8cc49660a754bd306f07d7590'
 assert sha(qa/'validation.json')==validation and sha(qa/'compare.json')=='0c1b4e45d991e082303a260e2cd10dee365fb561f443d3a53b4ec432e7ecc258'
 assert sha(b/'pilot.json')=='49a1c61522f7e8b6f046fe22237b8f3cea719d2a6fa2b4e8c5e742cf741946d0'
 assert sha(P/'trials/018-assembly.json')=='d50351c52a67e6c60a7c7ccf0af016e04eeb709d43df466c6a171a024e2dafe1'
 assert sha(qa/'levels.json')=='a3e772b3b647e88eb6d476a3f7ff164e76cb3aa246746f01a6eccdabaf62f21a'
 assert sha(qa/'monitor.json')=='fd06874165ef1a3bc8c637be9cc66f3e26b95d646cf1f8378a99b2cbbedce3fb'
 doc=read(qa/'validation.json');report=read(qa/'compare.json');monitor=read(qa/'monitor.json')
 assert doc['audio']==monitor['audio']=='a5801c26a578efc20c3716777f3dfe24f79cbdfe5654cc1cf2453fa0939fa9fb' and monitor['monitor']==sha(qa/'monitor.wav')
 assert len(report['referenceMap'])==10 and len(report['sourceWindows'])==4
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==monitor['samples'] and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6],strict=True))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==49 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups,strict=True))

 m=read(qa/'measures.json')
 assert sha(qa/'measures.json')=='9af6e2732090e49f180de817ae549d08e582068c5306890b304e4b4bfc25d364'
 assert sha(qa/'proof.jpg')=='113db4683d117f01705c198a520c0a35082d0cdd40a2e48cff9e00f593167158'
 assert sha(P/'measure018.py')==m['source'] and m['samples']==6192 and m['trace']==engine['trace']
 assert m['totals']=={'6':[6000]*4,'9':[1000]*4,'10':[1000]*3}
 assert report['cut']==game['decision'] and game['decision']['faceCameraExcluded']
 assert not game['publicApproved'] and not game['decision']['originalAudio']
 assert engine['neighborDuplicates']==0 and len(rec['wordEdges'])==18
 assert sha(P/'trials/018-speech.json')==rec['priorSpeechSha']
 assert rec['blindSha']=='1d6febd3a8bd071be83cc12f2364a221eb10ce411ca717c1a56e046e0b1210f6'
 assert [len(v['listened']) for v in rec['revisions']]==[31,8,2] and len(monitor['starts'])==12
 assert '플래닛 주 2에서' in ko[0] and '물으면' in ' '.join(ko)
 assert read(qa/'levels.json')['final']['input_tp']=='-1.86'
 stages=[
 dict(sources=[sha(P/'trials/018-source-notes.json'),sha(qa/'compare.json'),sha(qa/'measures.json'),sha(b/'pilot.json'),sha(P/'trials/018-assembly.json')],
  observations='A07의 빈 길, 근거리와 원거리, 판단 비용, 성격과 방향, 무리, 출구 공유를 열 구간으로 나눴다. 초반 시험에서는 걷는 사람이 반대로 향하거나 화면을 가렸고, 공연 쪽에 다가오는 손님이 겹쳤다.',
  actions='동물원에서 멈춘 사람과 다가오는 사람을 먼저 보여 주고, Unity 시장에서는 같은 100명으로 그리기와 길 찾기를 따로 비교했다. 촬영 방향과 이동 경로를 바꿔 세 차례 시험했다. 공연을 보는 방향, 가족이 고른 출구, 길이 막힌 뒤의 우회로를 각기 다른 색으로 표시했다.',
  recheck='게임의 개발 방식을 화면만 보고 추정하지 않았다. 원본 열 구간과 완성본을 대조했다. 100명이 걷는 상태에서 삼각형 359,653개와 125,322개를 확인했다. 1초 구간 4개는 각각 6천 회, 이후 7개는 각각 천 회다. 초록 범위 안의 반응과 가족이 두 길로 갈라지는 모습, 네 칸에서 여덟 칸으로 바뀐 길을 확인했다.',
  comparison=report['referenceMap'],gameWindows=report['sourceWindows']),
 dict(sources=[rec['blindSha'],sha(qa/'levels.json'),sha(qa/'monitor.json'),sha(P/'trials/018-speech.json')],
  observations='원음에서 매초가 몇 초로 인식됐다. 가족이 흩어지는 대사는 너무 짧았고 끝부분의 보폭과 길 안내를 설명하는 음량과 말끝도 어색했다.',
  actions='원음 31개를 듣고 8개를 바꿨다. 계산 결과와 두 갈래 길은 두 번째로 교체했다. 총 41개를 듣고 31개를 채택했다. 실제 단어 경계 18개를 추가로 써서 한영 자막을 49구간으로 나눴다. 첫 자막의 투는 게임 표기인 2로 바꾸고 조사와 다음 줄의 이 길을 구분했다.',
  recheck='최종 스테레오에서 만든 모노 확인본은 12구간으로 나누어 처음부터 끝까지 들었다. 4번은 질문 끝의 크기가 작아지지만 동작과 질문이 들린다. 9번의 짧은 멈춤과 23번의 숨소리가 있고, 방향을 묻는 횟수와 보폭, 안내도에 관한 답이 음악 위에서 들린다. 통합 −16.54 LUFS, 최대 −1.86 dBTP다. 두 판본에서 디코딩한 오디오가 청취 자료를 만든 원본과 일치한다.',
  listenedStarts=monitor['starts'],maxSeconds=10,decodedAudio=doc['audio']),
 dict(sources=[validation,doc['captioned'],doc['clean'],doc['encodedSha'],sha(qa/'proof.jpg')],
  observations='실제 관람객을 쓰는 표지, 상단 글자와 게임·시연 구분, 두 줄 자막과 화면 가장자리, 출구까지의 경로를 PC와 축소 표본으로 확인했다.',
  actions='첫 자막의 줄바꿈을 고쳤다. 375픽셀 폭에서도 숫자와 안내도, 고양이가 가리는 부분을 대조했다. 자막본과 클린본을 전부 디코딩해 프레임과 음성 시각, 자막 구간 앞뒤와 중간, 한영 설명 끝의 음악 크레딧을 검사했다.',
  recheck='각각 6,958장으로 115.97초다. 시연 6,192장은 연속 중복이 없고 게임 발췌 766장은 원래 시각이 모두 다르다. 두 판본에서 각 147장의 자막 시작·중간·끝과 전 프레임의 자막 상태를 대조하고 로컬 링크와 파일 해시를 확인했다. 실시간 전체 재생과 사람 승인은 별도다.')]
 release_local(validation,stages)
if __name__=='__main__':run()