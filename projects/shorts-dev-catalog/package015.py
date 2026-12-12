"""Connect a locally verified 015 cut after three recorded comparisons. Preserve prior cuts."""
from verify015 import *
import edit015 as e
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
 assert len(split())==35 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(P/'trials/015-source-notes.json')['gameCandidate']
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-106.80)<.001 and a['frames']==6408 and len(a['checks'])==105
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and source('A03')['url'] in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'015';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>오리와 눈먼 숲 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>106.80초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='39b9b6987256b837' and not (P/'delivery/015.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']==sha(refs/source('A03')['local'])
 assert rec['listenedRaw']==list(range(1,29)) and rec['retakesListened']==[10,13,22,24,26]
 assert sha(b/'pilot.json') and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==4914 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==1494
 assert sha(P/'trees015.py')==game['impl']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=15,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=6408/60,version='v1 · 음성 및 시연 수정본',reviews=summary,holds=[],files=files,frames=6408,unityFrames=4914,gameFrames=1494,
  sound=read(qa/'levels.json')['final'],audioReview='원음·재녹음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/015.json',d);print('Local packet',sha(P/'delivery/015.json'))
def run():
 validation='678168c8861b4b5c50fc869e7e6bd845c4e26d155b2d28c1883b0cda1c944cab'
 assert sha(qa/'validation.json')==validation and sha(qa/'compare.json')=='953b94d16c423550544d14421c9d9f5705daa3a49a00fbe3b190881b54446c5e'
 assert sha(b/'pilot.json')=='f82b1faf190364263ddf1529182f9c1b1726204c6c419bb22890ae5cdeabfc93'
 doc=read(qa/'validation.json');report=read(qa/'compare.json')
 assert doc['audio']=='0dc450bff446732153b574471d6accc807ffd82265b83c94ddbf300e18265b86'
 assert len(report['referenceMap'])==8 and len(report['sourceWindows'])==4
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==5127168 and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6]))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==35 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups))
 stages=[
 dict(sources=[source('A03')['url'],report['original'],sha(P/'trials/015-source-notes.json'),sha(P/'trials/015.json'),sha(qa/'compare.json'),h],
  observations='A03은 평면 문제에서 시작해 층의 이동, 강가, 옅은 색과 가림, 공기와 빛, 같은 그림의 색 변환으로 이어진다. 첫 시험에서 옆으로 본 세 장이 겹쳐 차이가 작았다. 실제 숲의 두 번째 장면에서도 카메라가 움직인다.',
  actions='기차 창으로 바꾸고 단면을 56도로 돌렸다. 기둥·숲·산의 10·4·1칸 이동을 먼저 보여 준다. 게임 장면은 색에 집중하도록 고쳤다. 가림 뒤에 착지점을 보여 주고 같은 흑백 숲을 금빛과 청록으로 바꿨다.',
  recheck='원본 여덟 구간과 완성본을 순서대로 대조했다. 375픽셀 표본에서 3718번에는 가지가 우체부를 가리지만 3934번에는 우체부와 노란 착지점이 보인다. 4883번에서 먼지와 불씨를, 5936번에서 청록색 결과와 명암표를 구분했다. 게임 발췌 네 곳의 시각은 서로 겹치지 않는다.',
  referenceMap=report['referenceMap'],sourceWindows=report['sourceWindows'],comparison=report['sheet'],frameSamples={str(n):sha(qa/f'encoded-{n}.png') for n in [3718,3934,4883,5936]}),
 dict(sources=[sha(P/'trials/015-assembly.json'),sha(b/'pilot.json'),sha(qa/'levels.json'),rec['blindSha'],doc['audio']],
  observations='원음에서 불분명한 말과 문장 끝이 있었고, 첫 자막에는 수사와 단위를 다른 줄에 놓은 곳이 있었다. 재인식에서도 숫자와 조사 등의 차이가 남았다.',
  actions='10·13·22·24·26만 다시 녹음하고 나머지 23개의 원음을 유지했다. 일곱 번째 대사의 숲은 시작점에서 자막을 나눴다. 10과 14의 줄바꿈과 한 칸 미만의 이동 표시를 고쳤다.',
  recheck='원음 28개와 다시 녹음한 다섯 개를 듣고 음악을 섞은 전체를 나누어 들었다. 숫자와 단위, 문장 끝이 음악에 가리지 않았다. 통합 음량은 −16.52 LUFS, 최대 피크는 −1.89 dBTP다. 두 영상과 청취한 믹스의 디코딩 오디오가 일치한다.',
  listenedStarts=[0,9.9,19.8,29.7,39.6,49.5,59.4,69.3,79.2,89.1,99],maxSeconds=10,decodedAudio=doc['audio']),
 dict(sources=[validation,doc['captioned'],doc['clean'],doc['encodedSha']],
  observations='자막본에서 글자 잘림과 누락, 클린본에서 본문 자막 잔류, 두 판본의 길이 차이를 확인했다.',
  actions='각 파일의 모든 프레임과 두 언어 자막 시각을 검사했다. 표지와 제목, 게임 출처와 수정 사항, 마지막 음악 표기, 플레이어와 로컬 파일 링크를 대조했다.',
  recheck='각각 6,408프레임, 106.80초다. 35개 자막의 첫 장과 가운데 장, 끝 장 총 105곳씩 비교했다. 누락 및 잔류 0장. 복사한 파일 해시와 링크 대상이 일치했다.',files=doc['files'])]
 release_local(validation,stages)
if __name__=='__main__':run()
