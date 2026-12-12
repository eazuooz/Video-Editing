"""Connect a locally verified 017 cut after three recorded comparisons. Preserve prior cuts."""
from verify017 import *
import edit017 as e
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
 assert len(split())==45 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(6504/60))<.001 and a['frames']==6504 and len(a['checks'])==135
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A06','B19'))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'017';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>하이파이 러시 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>108.40초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='f967ff8c0d9a1db3' and not (P/'delivery/017.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A06','B19')}
 assert rec['listenedRaw']==list(range(1,28))
 assert sha(b/'pilot.json')==read(P/'trials/017.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==5975 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==529
 assert sha(P/'rush017.py')==game['impl']
 assert len(engine['moves'])==23 and min(engine['moves'].values())>1 and len(engine['samples'])==69
 assert all(a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert len(engine['hashes'])+len(game['frames'])==timeline['frames']
 assert sha(Path(engine['folder']).parent/'trace.txt')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=17,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=6504/60,version='v1 · 볼과 옷깃의 선을 다르게 그리는 이유',reviews=summary,holds=[],files=files,frames=6504,unrealFrames=5975,gameFrames=529,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/017.json',d);print('Local packet',sha(P/'delivery/017.json'))

def run():
 pins={'validation.json': '053c9e1491343ada7e72a3664f26284107cb627e2fd1227b07bed56a5ad6d458', 'compare.json': 'db71cd4c858f452719afc89f51aebc6f9166538c508c792ff05a2e6f760e1a31', 'levels.json': 'ab61e87377ceda46625fa435cd6bc48e7658087941f3b527b8b90104351dd1ee', 'proof.jpg': 'e58f6e63a20434d0cf475194dc239f522cb8fe461653026ae868ef6fee13a1a0', 'monitor.json': 'db92cc418ff24b763b0cfe6bd2887d8063e60b6057bbffeaf9f5fd600548e95b', 'threshold.json': 'f050516e9b9610a07828d818c0fd95dcba0eb370993b45dfeb4e8df96ab0eba2', 'subtitles.json': '857061e05bfc400965bc62d554a81794c8b2f1b35ea9ebf4dccb3141048d1d01'}
 for file,digest in pins.items():assert sha(qa/file)==digest,file
 validation=pins['validation.json']
 assert sha(P/'trials/017-assembly.json')=='2c09c72baefd0108765497deafac3816cc5a387b77b79440fea2fe0139de5ee8'
 assert sha(b/'pilot.json')=='141d3071485ffc63a7bd4145e890bbcb86b85c697da22e942f07a89b11882639'
 assert sha(b/'blind-5f8c008c4bad9f985928'/'reviewed-voice.json')=='954b8cf0a5463b7ef10c1aaf6ca4d896753e2075518525b2de1058d5273f60bc'
 assert rec['blindSha']=='198af4cc5451a900ab56d9c9f477774579f4700dc51524375afa411d663e79df'
 assert rec['retakesListened'] and rec['retakes']==rec['revisions']['ids'] and len(rec['retakes'])==11
 assert sha(P/'drafts/017-voice-1.json')==rec['revisions']['priorPlan']
 assert len(rec['wordEdges'])==18 and set(rec['prefixes'])=={'18','21'}
 assert engine['sheetSha']==sha((b/rec['capture']['path']).with_suffix('.jpg'))
 assert engine['inputs']['driver']==sha(P/'film017.py')
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert all(sha(Path(engine['folder'])/file)==dig for file,dig in engine['hashes'].items())
 assert not game['publicApproved'] and not game['decision']['originalAudio']
 assert game['sheetSha']==sha((b/rec['panels']['path']).with_suffix('.jpg'))
 assert all(sha(Path(game['base'])/row['file'])==row['sha256'] for row in game['frames'])
 doc=read(qa/'validation.json');report=read(qa/'compare.json');monitor=read(qa/'monitor.json')
 assert doc['audio']==monitor['audio'] and monitor['monitor']==sha(qa/'monitor.wav')
 assert len(report['referenceMap'])==13 and len(report['sourceWindows'])==4
 assert report['cut']==game['decision'] and len(monitor['starts'])==11
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==monitor['samples'] and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6],strict=True))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==45 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups,strict=True))

 assert read(qa/'subtitles.json')==split()
 assert len(rec['panelReview']) and len(rec['engineReview'])==3
 assert sha(b/rec['capture']['path'])=='d479710a851d60ab40b550f3cf7bac6f9c549ecfc035e802beb876b9fce2f85c'
 assert sha(qa/'proof.jpg')=='e58f6e63a20434d0cf475194dc239f522cb8fe461653026ae868ef6fee13a1a0'
 assert sha(qa/'monitor.json')=='db92cc418ff24b763b0cfe6bd2887d8063e60b6057bbffeaf9f5fd600548e95b'
 assert sha(P/'trials/017-source-notes.json')=='8c870eda019c77203a3aeb6aae8a66c444757959afe422a8c702e2d77341949d'
 assert read(qa/'levels.json')['final']['input_tp']=='-1.84'
 checks=[]
 for i,c,t,r in trace(engine['folder'],engine['trace']):
  if 4<=c<=7:
   a=math.radians(r['sun'])
   v=max(0,.80831*math.cos(a)+.54903*math.sin(a))
   if v<.42 and round(v,2)==.42:checks.append(i)
   assert (math.floor(100*v)/100>=.42)==(v>=.42)
 assert checks==[339,426,427,778,1048]

 meter=read(qa/'threshold.json')
 assert meter['source']==doc['files']['captioned.mp4'] and meter['script']==sha(P/'incidence017.py') and meter['sheet']==sha(qa/'threshold.png')
 assert meter['corrected']==checks and meter['meterFrames']==1082 and len(meter['decoded'])==9
 stages=[
 dict(sources=[sha(P/'trials/017-source-notes.json'),pins['compare.json'],sha(b/'pilot.json'),rec['capture']['sha256'],rec['panels']['sha256']],
  observations='A06은 명암과 배경, 윤곽을 연결한다. B19는 한 인물에서 밝기와 반사, 그늘과 윤곽, 눈과 머리카락을 비교한다. 코에 남은 선과 지붕이 빛을 막아도 환한 얼굴이 각각 왜 문제인지 보여 줄 장면이 필요했다.',
  actions='게임의 볼과 목도리로 질문을 던졌다. 인형 두 개를 같은 조명 아래 두고 비교한 다음 한 인형과 지붕을 사용했다. 초반 시험에서 보이지 않던 지붕과 벽은 메시를 읽는 설정을 고치고 다시 촬영했다. 배경에 두 무늬를 포개고 얼굴에서는 선과 조명을 따로 조절했다.',
  recheck='참고작 2개의 13개 구간과 편집본의 화면을 나란히 대조했다. 단계가 갈리는 볼, 보라색에서 주황색으로 바뀌는 그늘, 옷깃과 단추의 선, 머리카락 사이 눈과 머리 위 빛띠를 확인했다. 지붕 아래에서도 환한 얼굴이 화살표가 닿은 뒤 어두워진다. 게임 연출 세 곳과 플레이 한 곳을 구분하고 시연을 게임의 내부 구현으로 단정하지 않았다.',
  comparison=report['referenceMap'],gameWindows=report['sourceWindows'],engineNotes=rec['engineReview']),
 dict(sources=[rec['blindSha'],rec['revisions']['audit'],pins['levels.json'],pins['monitor.json'],sha(P/'trials/017-assembly.json')],
  observations='도입이 빠르게 지나갔고 몇몇 어미의 크기가 작아졌다. 재요와 걷혔죠는 인식 표기만으로 뜻을 정하기 어려웠다.',
  actions='원음 27개를 듣고 11개 대사를 다듬어 다시 읽고 들었다. 16개는 그대로 보존했다. 실제 단어 시작점을 추가로 18곳 골라 한영 자막을 나눴고, 두 표기 차이가 있는 자막은 다음 단어 깊이나와 문제는으로 전환했다.',
  recheck='처음부터 끝까지 믹스를 11구간으로 나누어 들었다. 법선 설명이 이어지는 7.4초부터 한 번 더 들었다. 첫 문장과 코를 묻는 문장의 뒷부분이 약해지지만 보세요와 않나요가 들린다. 깊이를 재는 설명과 앞머리 뒤 눈, 빛띠 설명도 음악 위로 들린다. 통합 −16.52 LUFS, 최대 −1.84 dBTP다. 두 판본에서 디코딩한 오디오와 청취 파일의 원본이 일치한다.',
  listenedStarts=monitor['starts'],additionalListen=7.4,maxSeconds=10,decodedAudio=doc['audio']),
 dict(sources=[validation,doc['captioned'],doc['clean'],doc['encodedSha'],pins['proof.jpg'],pins['threshold.json']],
  observations='처음에는 빛을 받는 정도를 반올림해 0.42 미만인 다섯 장에 0.42가 표시될 수 있었다. 경계에서 숫자와 밝기 판정이 다르게 읽힐 수 있었다.',
  actions='숫자를 소수 둘째 자리에서 내림으로 표시했다. 빛의 방향과 표면의 방향을 구분하도록 볼의 방향을 비교한다는 문구를 넣었다. 축소 표본에서 글자, 표지, 화살표, 자막 여백을 확인했다. 한영 자막 45구간의 시각, 양쪽 설명과 음악 크레딧의 위치를 확인했다.',
  recheck='밝기 수치가 나오는 1,082장의 방향과 경계를 대조했다. 동영상에서 9장을 다시 꺼내 0.41과 0.42 전환, 지붕의 가림 판정을 확인했다. 각 판본은 108.40초, 언리얼 5,975장과 게임 529장이다. 각각 6,504장을 디코딩해 시각과 자막 상태를 검사하고 자막 시작·중간·끝 135장을 원래 합성과 대조했다. 두 판본의 파일 해시와 로컬 링크를 확인했다. 전 구간 실시간 재생과 사용자 승인은 별도다.',lightFrames=meter['decoded'])]
 release_local(validation,stages)
if __name__=='__main__':run()
