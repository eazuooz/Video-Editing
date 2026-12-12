"""Connect a locally verified 016 cut after three recorded comparisons. Preserve prior cuts."""
from verify016 import *
import edit016 as e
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
 assert len(split())==31 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(P/'trials/016-source-notes.json')['gameCandidate']
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-84.50)<.001 and a['frames']==5070 and len(a['checks'])==93
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and source('A04')['url'] in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'016';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>호그와트 레거시 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>84.50초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='f423e1ae7364f91f' and not (P/'delivery/016.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']==sha(refs/source('A04')['local'])
 assert rec['listenedRaw']==list(range(1,24)) and rec['retakesListened']==[5,9,18]
 assert sha(b/'pilot.json')==read(P/'trials/016.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3976 and len(game['frames'])==2*len(set(r['sourcePts'] for r in game['frames']))==1094
 assert sha(P/'hats016.py')==game['impl']
 assert len(engine['changes'])==12 and not engine['neighborDuplicates']
 assert all(a['sourcePts']==z['sourcePts'] and a['sha256']==z['sha256'] for a,z in zip(game['frames'][::2],game['frames'][1::2],strict=True))
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=16,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=5070/60,version='v1 · 우체부와 모자 수정본',reviews=summary,holds=[],files=files,frames=5070,unityFrames=3976,gameFrames=1094,
  sound=read(qa/'levels.json')['final'],audioReview='원음·재녹음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/016.json',d);print('Local packet',sha(P/'delivery/016.json'))
def run():
 validation='f7c154f6eebf72879a2b3eb35d98de2f9aa8cb610884c6b4c0477f7840ac5213'
 assert sha(qa/'validation.json')==validation and sha(qa/'compare.json')=='84ef89b0e156fc4584d3f5fc6786dd779d7b7ed36ee71dcb97b9a2d3800da21e'
 assert sha(b/'pilot.json')=='8842ff15e19f0d6c08032ed5e0404e0cf359c62ce4ccb3cd20c3922371257a4b'
 assert sha(P/'trials/016-assembly.json')=='ab666c29cf43aac0da28eddf83e1fa413362527960be986e017404e0540027a7'
 assert sha(qa/'levels.json')=='bb4250aa9889829201dba68ed84b46d2be13410d3e4a1c0473df47f9b790458d'
 doc=read(qa/'validation.json');report=read(qa/'compare.json')
 assert doc['audio']=='4d268102e47ffa84ed78ffccbda97166fe20073a6488202bba20fc27e5a3c19f'
 assert len(report['referenceMap'])==9 and len(report['sourceWindows'])==3
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==4056064 and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6],strict=True))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==31 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups,strict=True))
 stages=[
 dict(sources=[source('A04')['url'],report['original'],sha(P/'trials/016-source-notes.json'),sha(P/'trials/016.json'),sha(qa/'compare.json'),h],
  observations='A04에서 머리 관통, 조합별 제작 비용, 착용 제한, 전부 가리기, 붙임 머리, 일부만 줄이기와 해제 오류를 확인했다. 초기 촬영에서는 두 모자의 챙이 맞닿고 실제 게임의 카메라가 멀어질 때 확대창에서 머리가 벗어났다.',
  actions='귀 옆이 보이는 게임 세 구간을 골라 같은 시각의 확대창을 머리 위치에 맞췄다. 우체부의 챙과 화각을 바꿨다. 머리 20종과 모자 30종의 곱을 보여 주고 600이라는 결과는 대사에 맞춰 공개했다. 모자를 먼저 없앴을 때와 윗머리까지 동시에 되돌릴 때를 비교했다.',
  recheck='A04와 9구간을 대조했다. 375픽셀 표본에서 104번의 분홍 옆머리, 2488번의 넓은 챙과 3552번의 맨머리를 확인했다. 1729번에서 600가지가 보인다. 3194번의 같은 앞머리, 4298번의 빈 정수리와 납작한 정수리, 4973번의 동시 복원이 구분된다. 실제 게임의 내부 구현으로 단정하지 않았다.',
  referenceMap=report['referenceMap'],sourceWindows=report['sourceWindows'],comparison=report['sheet'],frameSamples={str(n):sha(qa/f'encoded-{n}.png') for n in [104,1729,2488,3194,3552,4298,4973]}),
 dict(sources=[sha(P/'trials/016-assembly.json'),sha(b/'pilot.json'),sha(qa/'levels.json'),rec['blindSha'],doc['audio']],
  observations='초기 음성 5번 후반이 약해지고 9번 끝이 급하게 끊겼다. 18번은 챙 발음이 모호하고 최대 진폭을 넘긴 표본이 있었다.',
  actions='5·9·18번 대사를 다듬어 같은 목소리로 다시 만들고 20개는 원음을 유지했다. 7번 수식의 공개 시점과 자막 분리는 실제 발화에 맞췄다. 재인식의 숫자·조사 차이와 9번 끝음 경고도 대조했다.',
  recheck='원음 23개와 새 음성 3개를 듣고 음악을 섞은 84.50초 전체를 나누어 들었다. 9번 줄어듭니다의 끝이 들린다. 12번 꺼 볼게요의 끝이 빠르지만 누락은 없다. 통합 음량 −16.46 LUFS, 최대 피크 −1.80 dBTP다. 양쪽 MP4와 청취한 믹스의 디코딩 오디오가 같다.',
  listenedStarts=[0,9.9,19.8,29.7,39.6,49.5,59.4,69.3,79.2],maxSeconds=10,decodedAudio=doc['audio']),
 dict(sources=[validation,doc['captioned'],doc['clean'],doc['encodedSha']],
  observations='게임 원본의 초당 30장을 60장으로 내보낼 때의 중복과 실제 속도, 자막 유무와 두 판본의 재생 길이, 표지 위치를 검사했다.',
  actions='게임 원본의 시각과 화면 해시를 두 장씩 짝지어 대조했다. 두 파일의 전 프레임, 두 언어 자막 시각, 실제 게임 표지, 출처와 음악 수정 내역, 로컬 재생 링크를 확인했다.',
  recheck='두 판본은 각각 5,070장, 84.50초다. 게임은 서로 다른 시각 547개를 각각 두 장씩 사용했고 Unity 3,976장 중 연속 중복은 없다. 자막 31구간의 시작·중간·끝을 파일당 93장씩 대조했다. 자막 누락과 잔류가 없고 링크 대상과 복사본 해시가 일치했다.')]
 release_local(validation,stages)
if __name__=='__main__':run()
