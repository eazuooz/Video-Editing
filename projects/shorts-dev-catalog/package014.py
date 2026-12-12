"""Connect a locally verified 014 cut after three recorded comparisons. Preserve prior cuts."""
from polish014 import *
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
 assert version=='b98dbd2a8172f212'
 e.check_inputs();v.validate_encoded()
 check=read(qa/'validation.json');assembly=e.rec;levels=read(qa/'levels.json')
 assert check['audio']==first['audio'] and check['encodedSha']==sha(qa/'encoded.json')
 assert read(qa/'change.json')['source']==sha(P/'polish014.py')
 assert all(sha(dest/f)==dig for f,dig in check['files'].items())
 assert check['files']['captioned.mp4']!=first['files']['captioned.mp4']
 assert len(check['files'])==9 and not assembly['humanApproved']
 assert sha(e.media/'master.m4a')==levels['aac']
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert a['duration']==88.90 and a['frames']==5334 and len(a['checks'])==84
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==first['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert e.plan['footageCredit']['url'] in t and e.plan['footageCredit']['author'] in t and source('A02')['url'] in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==first['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'014';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>셀레스트 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>88.90초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 timing=read(e.b/e.rec['timing']['path'])
 original=read(P/'trials/014.json')['source']['A02']
 topic=source('A02')
 assert sha(refs/topic['local'])==original['video']['combinedSha']
 ranges=[(0,5.8,1,2),(5.8,10.4,3,6),(10.4,17.8,7,8),(17.8,25,9,11),(25,34.2,12,14),(34.2,44.3,15,18),(44.3,48.8,19,19),(48.8,54.1,20,21),(54.1,58.967,22,23)]
 relation=[dict(ref=[a,b],cutFrames=[e.cues[i-1]['start'],e.cues[j-1]['start']+e.cues[j-1]['count']],cues=[i,j]) for a,b,i,j in ranges]
 assert relation[-1]['cutFrames'][1]==5334
 assert first['audio']=='75f6ec705398b79a8091a6766f109e6fddeb8d143a3cf1b9d71e0623d3f63e2f'
 assert len(e.game['frames'])==len({x['sourcePts'] for x in e.game['frames']})==1180
 assert len(e.engine['hashes'])==4154
 assert e.engine['pixelTests']['samples']==3456
 assert e.game['impl']==sha(P/'track014.py')
 assert e.rec['listenedRaw']==list(range(1,24))
 assert sha(qa/'validation.json')=='d6570f11fd5adae01de11e3a982746c440f3e71931b5fec768957c8b10ecca3a'
 mapping=[]
 for z in e.game['frames']:
  if not mapping or mapping[-1]['window']!=z['sourceWindow']:
   mapping.append(dict(window=z['sourceWindow'],first=z['frame'],startMs=z['sourcePts']))
  mapping[-1].update(last=z['frame'],lastMs=z['sourcePts'])
  window=e.plan['gameShots'][z['sourceWindow']]
  assert window['start']<=z['sourcePts']/1000<window['end']
 assert len(mapping)==4
 stages=[
 dict(sources=[topic['url'],original['video']['combinedSha'],original['asrSha'],sha(P/'plans/014.json'),sha(baseqa/'validation.json')],observations='A02는 계산 부담과 병렬 처리, 옆 칸의 한계 뒤에 용어를 공개한다. 색상, 읽는 위치, 물결, 안개, 불빛이 차례로 붙는다. 첫 편집본의 옆 칸 표식은 축소하면 작았다.',
 actions='전용 등불 실험에서 이 순서를 유지했다. 확대할 위치를 카메라 이동에 맞춰 고치고, 어두운 출구는 앞 방의 다른 시각으로 교체했다. 첫 렌더 대조 후 나와 옆 칸의 계산 상태를 별도 상자로 확대하고 동시에 흘러가는 점을 추가했다.',
 recheck='수정본의 375픽셀 표본에서 두 칸과 미완성 표시를 구분했다. 실제 게임에서 본 광원과 독립 시연을 구분하고 내부 구현을 단정하지 않았다.',firstFiles=first['files'],referenceMap=relation,sourceWindows=mapping,comparison=sha(qa/'compare.jpg'),realTimePlayback=False,userApproved=False),
 dict(sources=[sha(P/'trials/014-assembly.json'),sha(e.b/'pilot.json'),sha(qa/'change.json'),sha(qa/'levels.json')],observations='시연의 읽는 방향과 옮겨진 불빛의 방향은 반대다. 23개 원음의 전사 차이와 짧은 문장 끝을 다시 확인했다.',
 actions='원본 위치와 새 위치를 다른 색으로 표시하고 두 칸을 한 줄에 뒀다. 23개 원음을 나누어 들었고 음악과 합친 전체 음성도 겹치는 아홉 구간으로 나누어 들었다.',
 recheck='우측 두 칸에서 읽은 불빛은 135픽셀 왼쪽에 보인다. 630줄 위쪽은 고정된다. 08, 13, 16, 17과 마지막 종결을 구분할 수 있었고 음악이 대사를 가리지 않았다. 수정 전후 디코딩 음성은 같다.',diag=read(P/'trials/014.json')['grid'],decodedAudio=first['audio'],listenedStarts=[0,9.9,19.8,29.7,39.6,49.5,59.4,69.3,79.2],maxSeconds=10,realTimePlayback=False,userApproved=False),
 dict(sources=[sha(qa/'validation.json'),sha(qa/'clean-audit.json'),sha(qa/'captioned-audit.json')],observations='두 버전 중 2차 렌더만 로컬 재생 화면에 연결한다.',
 actions='자막과 클린 영상의 전 프레임, 자막 경계, 한영 문장과 마지막 음악 크레딧, 실제 게임 표지와 플레이어의 로컬 링크를 대조했다.',
 recheck='두 파일에서 각각 5,334프레임을 디코딩했다. 자막 28개에 대해 시작, 중간, 마지막 총 84곳씩 비교했다. 음성과 파일 해시가 일치하고 표시 자막이 빠지거나 클린 화면으로 넘어간 프레임이 없었다.',files=files,realTimePlayback=False,userApproved=False)]
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=14,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=5334/60,version='v1 · 수정 2',reviews=summary,holds=[],files=files,frames=5334,unityFrames=4154,gameFrames=1180,
  sound=read(qa/'levels.json')['final'],audioReview='전체 구간 분할 청취 · 수정본 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/014.json',d);print('Local packet',sha(P/'delivery/014.json'))
if __name__=='__main__':run()
