"""Connect a locally verified 019 cut after three recorded comparisons. Preserve prior cuts."""
from verify019 import *
import edit019 as e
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
 assert len(split())==46 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(P/'trials/019-source-notes.json')['gameCandidate']
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(7881/60))<.001 and a['frames']==7881 and len(a['checks'])==138
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and source('A08')['url'] in t
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'019';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>트랙매니아 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>131.35초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='af19d6b259848028' and not (P/'delivery/019.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']==sha(refs/source('A08')['local'])
 assert rec['listenedRaw']==list(range(1,33))
 assert sha(b/'pilot.json')==read(P/'trials/019.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==6973 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==908
 assert sha(P/'race019.py')==game['impl']
 assert len(engine['changes'])==12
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
 d=dict(n=19,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=7881/60,version='v1 · 두 장 사이 결승 시각',reviews=summary,holds=[],files=files,frames=7881,unityFrames=6973,gameFrames=908,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/019.json',d);print('Local packet',sha(P/'delivery/019.json'))
def run():
 validation='a84ca5fa8fca0d5526ee4d0727e4c841ec895b35703b6d8246dd390e97996340'
 assert sha(qa/'validation.json')==validation and sha(qa/'compare.json')=='0f67a608f30f5be63a827e1c5f1621b2cb033c0fdcff4e19b9215b51a841d803'
 assert sha(b/'pilot.json')=='df60c605877149760dbcd5bc5a29b2fd29b806a10ef4b66b54f6c91815480f2e'
 assert sha(P/'trials/019-assembly.json')=='e9f1d361e74c56557f163a097a4fbb2608d7a47257d0e2b1c9a9c2102de6520b'
 assert sha(qa/'levels.json')=='722f4a88a9e2f138c03b84e828b2646e690715d5ce119d70978b64baee4440da'
 assert sha(qa/'monitor.json')=='0bccf1f30e0068dc971bbf8b21b256ad1fcfae9f1db1a0cc659160321d13dea6'
 doc=read(qa/'validation.json');report=read(qa/'compare.json');monitor=read(qa/'monitor.json')
 assert doc['audio']==monitor['audio']=='5c366a81e9279dd1bd13f87a3de129388dc1f6dacbc861a0c37a93c587a368d5' and monitor['monitor']==sha(qa/'monitor.wav')
 assert len(report['referenceMap'])==8 and len(report['sourceWindows'])==3
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==monitor['samples'] and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6],strict=True))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==46 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups,strict=True))

 m=read(qa/'motion.json')
 assert sha(qa/'motion.json')=='9d29e5e1c3fd4347066b58b7901472ec25cb89a4f1d0eb53adb87a0fc3afc4f3'
 assert m['source']==doc['files']['captioned.mp4'] and m['inputs']==validation and m['tool']==sha(P/'motion019.py')
 assert report['cut']==game['decision'] and game['decision']['skip']==[39500,39900]
 assert not engine['neighborDuplicates']
 assert rec['lastRetakesHeard']==[24,30] and rec['retakes']==rec['retakesListened']==[6,13,15,20,24,26,29,30]
 assert sha(b/('blind-'+rec['voice'][:20])/'reuse.json')==rec['reuse']
 assert all(sha(dest/k)==v for k,v in doc['files'].items())
 stages=[
 dict(sources=[source('A08')['url'],report['original'],sha(P/'trials/019-source-notes.json'),sha(P/'trials/019.json'),sha(qa/'compare.json'),h],
  observations='A08의 초당 장수와 부드러움, 픽셀 반올림, 두 위치 사이의 시간 추정, 지역별 갱신 차이와 경과 시간, 입력 대기를 대조했다. 처음 편집은 원본의 검은 전환과 빈 하늘이 확대됐고 기록은 게임의 자체 표시로 오해될 수 있었다.',
  actions='게임 원본 중 전환 24장을 제외하고 접근 구간을 늘렸다. 기록은 영상에 적힌 값이라고 명시했다. TV 갱신 차이는 두 차가 실제로 벌어지는 구간으로 옮겼다. 결승 위치는 자체 등속 모형에서만 추정하고 누적 오차와 보간을 서로 다른 눈금으로 구별했다.',
  recheck='A08과 편집본의 여덟 구간을 비교했다. 375픽셀에서 71번과 7509번의 원본 기록, 2604번의 계산값과 표시값, 4029번의 1m와 결승선, 4552번의 보간, 5513번에서 벌어진 차와 6276번에서 맞춰진 위치, 7105번의 깃발 확대창을 확인했다. 통과 순간이 나온 것처럼 설명하지 않는다.',
  referenceMap=report['referenceMap'],sourceWindows=report['sourceWindows'],omittedSourceMs=game['decision']['skip'],comparison=report['sheet'],frameSamples={str(n):sha(qa/f'encoded-{n}.png') for n in [71,2604,4029,4552,5513,6276,7105,7509]}),
 dict(sources=[sha(P/'trials/019-assembly.json'),sha(qa/'monitor.json'),sha(qa/'levels.json'),rec['blindSha'],doc['audio']],
  observations='13번과 26번 끝이 불명확했고 6·29·30번의 후반 음량이 줄었다. 두 번째 24번은 시작이 세 번 반복됐고 30번은 마지막 소리와 파일 끝이 맞닿았다.',
  actions='대사 8개를 다시 만들고 그중 24·30번을 한 번 더 바꿨다. 기존 24개 원음 및 단어 경계를 보존했다. 20번은 보관으로 인식됐지만 음성 대조에서 보간으로 들려 화면에 보간의 뜻도 함께 표시했다. 수치와 단위의 표기 차이를 분리해 14곳의 자막 전환을 실제 단어 시점에 맞췄다.',
  recheck='원음 32개와 새 녹음 8개 및 추가 녹음 2개를 들었다. 마지막 믹스의 모노 확인용 복사본을 14구간으로 나누어 전체를 청취했다. 15번 후반이 작아지지만 알아볼게요까지 들린다. 24번의 반복과 30번의 급한 끝맺음이 없어졌다. 통합 −16.57 LUFS, 최대 −1.78 dBTP다. 자막본과 클린본의 디코딩 오디오가 모두 청취 자료를 만든 스테레오 원본과 일치한다.',
  listenedStarts=monitor['starts'],maxSeconds=10,decodedAudio=doc['audio']),
 dict(sources=[validation,doc['captioned'],doc['clean'],doc['encodedSha'],sha(qa/'motion.json')],
  observations='두 판본의 화면과 소리, 자막 시작과 끝, 실제 초당 움직임과 도착점, 입력 대기 중 움직이는 깃발 및 파일 연결을 확인했다.',
  actions='압축을 푼 화면에서 차체 중심의 이동을 직접 측정했다. 게임 908장의 원본 시각을 대조하고 모든 출력 프레임과 오디오 시각, 두 언어 자막, 실제 게임 표지, 크레딧과 링크를 검사했다.',
  recheck='각각 7,881장, 131.35초다. 한 구간에서 60회와 30회, 다른 구간에서 60회와 50회 이동했다. 이동 거리 차이는 93.83픽셀에서 보정 뒤 0.02픽셀이 됐다. 대기 중 161장에서는 두 차의 위치가 유지되고 깃발은 움직였다. 시연 6,973장 중 연속 중복이 없다. 자막 46구간의 시작·중간·끝을 파일당 138장 대조했다. 두 파일에서 자막 누락·잔류가 없고 로컬 링크와 파일 해시가 일치했다.')]
 release_local(validation,stages)
if __name__=='__main__':run()
