"""Connect a locally verified 013 cut after three recorded comparisons. Preserve prior cuts."""
from polish013 import *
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
 assert version=='23339739fb45c949'
 e.check_inputs();v.validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['audio']==first['audio'] and check['encodedSha']==sha(qa/'encoded.json')
 assert read(qa/'change.json')['source']==sha(P/'polish013.py')
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert check['files']['captioned.mp4']!=first['files']['captioned.mp4']
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert a['duration']==90.75 and a['frames']==5445 and len(a['checks'])==90
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==first['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert e.plan['credit']['url'] in t and e.plan['credit']['author'] in t and source('A01')['url'] in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==first['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'013';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>서브노티카 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>90.75초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
 for name in check['files']:
  page+='<a style="color:#79e3ce;padding:5px" href="'+(folder/name).as_uri()+'">'+html.escape(name)+'</a> '
 doc=folder/'player.html';content=(page+'</body></html>').encode()
 if not doc.exists():doc.write_bytes(content)
 assert doc.read_bytes()==content
 parsed=Links();parsed.feed(doc.read_text('utf8'))
 assert {f.name for f in parsed.paths}==set(check['files'])
 for file in parsed.paths:assert file.parent==folder and sha(file)==check['files'][file.name]
 return folder,dict(check['files'],**{'player.html':sha(doc)})
def run():
 folder,files=stage()
 timing=read(e.b/e.rec['timing']['file'])
 original=read(P/'trials/013-sources.json')['reference'];topic=source('A01')
 assert sha(refs/topic['local'])==original['sha256']
 ranges=[(0,10,1,7),(10,30,8,11),(30,45,12,17),(45,63,18,22),(63,76,23,24),(76,79.8,25,26)]
 relation=[dict(ref=[a,b],cutFrames=[e.cues[i-1]['start'],e.cues[j-1]['start']+e.cues[j-1]['count']],cues=[i,j]) for a,b,i,j in ranges]
 assert relation[-1]['cutFrames'][1]==5445
 stages=[
 dict(sources=[original,sha(P/'plans/013.json'),sha(baseqa/'validation.json')],observations='정보 과부하, 단계 해제, 그림과 수치 구분, 시각적 위계, 조종석 시점, 복잡한 배경의 순서다. 첫 편집에서는 몸으로 느끼는 몰입의 이점과 화면 중앙으로 시선을 모으는 이유가 암시로 남았다.',
 actions='여러 게임 대신 잠수 과제 하나로 연결했다. 20과 21의 표식에 조종석과 몰입의 관계, 돌아보면 놓치는 단점을 붙였다. 23과 24는 기포 속에서도 중앙에 경고를 둔 이유를 명시했다.',
 recheck='수정한 표식은 20–24의 실제 조종석, 시야 밖 계기, 중앙 경고 순서에 맞춘다. 원본 영상과 음성은 새 편집본에 넣지 않았다. 실제 제작사의 구현과 자체 실험을 분리했다.',mapping=relation,comparison=e.plan['refmap'],baseline=first['files']['captioned.mp4']),
 dict(sources=[sha(P/'trials/013-listen-v1.json'),sha(P/'trials/013-assembly.json'),sha(qa/'levels.json'),sha(qa/'change.json')],observations='06 첫 읽기에서 음절이 반복됐고 13의 짧은 발화와 일부 어미는 추가 확인이 필요했다. 첫 렌더에서 작은 화면의 산소와 수심 숫자가 작고 장비 확대창에는 원본 조작 안내가 걸쳤다.',
 actions='6개 대사를 교체하고 원음 20개를 그대로 썼다. 22의 위험할 발화에서 시야 경고가 나타나도록 같은 궤적의 두 촬영을 맞췄다. 확대창에서 주변부를 덜어 내고 같은 프레임의 숫자를 키웠다.',
 recheck='수정한 06은 질문이 한 번에 들린다. 02, 08, 19, 21의 어미가 음악 위에서도 구분된다. 21의 산소계는 문맥과 청취를 기준으로 원문을 유지한다. 1차 MP4에서 추출한 전 구간을 10개 조각으로 나눠 청취했다. 두 편집본의 디코딩 오디오가 모두 같다. 375픽셀 시험에서 산소와 수심, 경고 표시를 확인했다.',
 listenedSeconds=[[0,8.215],[8.2,17.71],[17.70,27.61],[27.6,36.36],[36.35,45.98],[45.97,57.43],[57.42,67.16],[67.15,76.7],[76.69,83.83],[83.82,90.75]],sameDecodedAudio=first['audio'],realTimePlayback=False,userApproved=False),
 dict(sources=[sha(qa/'validation.json'),sha(qa/'clean-audit.json'),sha(qa/'captioned-audit.json')],observations='수정본과 첫 렌더를 구분하고 재생 목록의 파일과 실제 재생 경로가 일치하는지 대조했다.',
 actions='수정본만 별도 출력 폴더에 복사했다. 두 영상, 양쪽 자막, 게임 표지, 제목과 설명을 검증하고 로컬 재생 화면에서 각 링크를 다시 해석했다.',
 recheck='두 영상 각각 5,445프레임을 디코딩했다. 30개 자막의 시작, 중간, 마지막 프레임을 소스와 대조했다. 두 파일의 오디오가 일치하고 한영 자막과 크레딧, 경로 및 해시가 일치한다.',files=files,realTimePlayback=False,userApproved=False)]
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=13,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=5445/60,version='v1 · 수정 2',reviews=summary,holds=[],files=files,frames=5445,unityFrames=4018,gameFrames=1427,
  sound=read(qa/'levels.json')['final'],audioReview='전체 구간 분할 청취 · 수정본 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/013.json',d);print('Local packet',sha(P/'delivery/013.json'))
if __name__=='__main__':run()
