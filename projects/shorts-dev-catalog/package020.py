"""Connect a locally verified 020 cut after three recorded comparisons. Preserve prior cuts."""
from verify020 import *
import edit020 as e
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
  assert abs(a['duration']-(9148/60))<.001 and a['frames']==9148 and len(a['checks'])==168
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A09',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'020';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>포켓몬 레전드 Z-A · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>152.47초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='3fb5dad2f3f62d43' and not (P/'delivery/020.json').exists()
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A09',)}
 assert rec['listenedRaw']==list(range(1,38))
 assert sha(b/'pilot.json')==read(P/'trials/020.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==8276 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==872
 assert sha(P/'rush020.py')==game['impl']
 assert len(engine['changes'])==24 and engine['depth']==read(b/read(P/'trials/020.json')['proof'])['checks']
 assert all(a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert len(engine['hashes'])+len(game['frames'])==timeline['frames']
 assert sha(Path(engine['folder'])/'trace.txt')==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=20,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=9148/60,version='v1 · 등대가 보는 깊이와 먼 그림자의 네 방향',reviews=summary,holds=[],files=files,frames=9148,unityFrames=8276,gameFrames=872,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/020.json',d);print('Local packet',sha(P/'delivery/020.json'))


def check_raw():
 assert sha(P/'trials/020-assembly.json')=='c55fad5f2e3586a7c629828ecf2375fde80f12a80a7c573c1ad6e6aa1148da12'
 assert sha(P/'trials/020-source-notes.json')=='974cb783b0bfa4b4a05e58562bc6cc8c1ac35104ea9e4de4984856c82e38eef1'
 assert sha(P/'trials/020-speech.json')=='c57b6d113ff28b8d581b852df7343cc3143c467b4918fc35cd2e2ac08f9314ff'
 assert sha(b/'pilot.json')=='c9865eeb0c05d718cfeba14ecc009aba93cafd029a1eec5d56e8e1a1e3d3a85b'
 assert sha(b/read(P/'trials/020.json')['proof'])=='4d1719f65f02473a3183702921ff56bb6ba6f0baa00ad31daf3d3fff08ff728f'
 assert sha(blind/'reviewed-voice.json')=='14ae814ec3d5a6cb1674c02d531ccf0f6f9f9f2e28b27f0d0f2df3cfe9713786'
 assert rec['blindSha']=='3b99d4d429ea6638a6755cbbc83a950147ea8b134e67d3e07d2d069b99ddd168'
 assert rec['retakesListened'] and rec['retakes']==rec['revisions']['ids'] and len(rec['retakes'])==18
 assert sha(P/'drafts/020-voice-1.json')==rec['revisions']['priorPlan']
 reject=rec['revisions']['rejected']
 assert sha(P/'drafts/020-voice-2.json')==reject['plan'] and reject['rejectedItem']['samples']==518400
 assert rec['voice']!=reject['voice'] and cues[9]['samples']==101760 and cues[9]['id']==10
 assert len(rec['wordEdges'])==19 and set(rec['prefixes'])=={'1','14','18'}
 assert engine['sheetSha']==sha((b/rec['capture']['path']).with_suffix('.jpg'))
 assert sha(P/'film020.py')=='2635321d82b648c4490ee0b681b833f0dbf8f72143b63aa24b6fdac3aacd386b'
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert engine['inputs']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert all(sha(Path(engine['folder'])/file)==dig for file,dig in engine['hashes'].items())
 assert not game['publicApproved'] and not game['decision']['originalAudio']
 assert game['sheetSha']==sha((b/rec['panels']['path']).with_suffix('.jpg'))
 assert all(sha(Path(game['base'])/row['file'])==row['sha256'] for row in game['frames'])
 assert read(qa/'subtitles.json')==split()
 assert sha(b/rec['capture']['path'])=='e3cd43b20644a21321854401aea8be104726818295ffdf78083a236f07e3c185'
 depth=engine['depth']
 assert 4.36<depth['occluded']<4.37 and depth['clear']>8
 assert len({(r['x'],r['y'])for r in depth['layers']})==4 and all(r['pixels']>0 for r in depth['layers'])
 assert depth['shadowCounts']==dict(step32=30,step64=127,close=245,far=36,left=766,right=803)
 assert engine['neighborDuplicates']==549 and engine['longestByCue']['14']==270
 assert 'Z-A.' in split()[0]['ko'] and all(sha(qa/('check-%02d.png'%i))==sha(b/'edition-a83bf6036963af42'/('check-%02d.png'%i)) for i in range(1,56))
 assert read(qa/'levels.json')['final']['input_tp']=='-1.87'
def check_master(pins):
 for file,digest in pins.items():assert sha(qa/file)==digest,file
 check_raw()
 doc=read(qa/'validation.json');report=read(qa/'compare.json');monitor=read(qa/'monitor.json')
 assert doc['audio']==monitor['audio']=='7d07021b02fb13e872616049ade5b01e61c9103a0c44ceb5da4fd67ce4f77bb2' and monitor['monitor']==sha(qa/'monitor.wav')
 assert len(report['referenceMap'])==10 and len(report['sourceWindows'])==4
 assert report['cut']==game['decision'] and monitor['starts']==[round(i*9.9,1) for i in range(16)]
 for item in ('captioned','clean'):
  audit=read(qa/(item+'-audit.json'))
  assert audit['decodedSamples']==monitor['samples'] and all(a<limit for a,limit in zip(audit['anchorMax'],[6,10,6],strict=True))
 groups=(dest/'en.srt').read_text('utf8').strip().split('\n\n')
 ko=(dest/'ko.srt').read_text('utf8').strip().split('\n\n')
 assert len(ko)==len(groups)==56 and all(x.splitlines()[:2]==y.splitlines()[:2] for x,y in zip(ko,groups,strict=True))
 assert all(' '.join(x.splitlines()[2:])==s['ko'] and ' '.join(y.splitlines()[2:])==s['en'] for s,x,y in zip(split(),ko,groups,strict=True))
 return doc,report,monitor

def run():
 pins={'compare.json':'8844a6fdf9010bd1e49fe6e8db02d81df69693638821e43f0e2b16dc5f9b481d',
       'encoded.json':'74ce3b38a8b59b622bfa5ba614d5f223737f9e4023944ebb94a80b51d29992ff',
       'levels.json':'e448ebe7c829b2c5b8ded2d5314c1b82df59fb1de17097e0f06b872bf9558888',
       'monitor.json':'07f767d638985ba14ff72a7c0d588c58ae874cc29739498b2d0f9516ada14b61',
       'proof.jpg':'907d4214f929de3b8f593cfef3c0ab4fd9d07d0967b25560743d60b91816726c',
       'subtitles.json':'f2f7d0816dcd61c71557d4b8fed9559655f1172928c31edfab1d68a43e5eb1ed',
       'validation.json':'a91a2e2b9e5be10dc6e6039ab79647d15daf4a90abecfbb2a18467dae489c766'}
 doc,report,monitor=check_master(pins)
 validation=pins['validation.json']
 rows=[json.loads(l)for l in Path(engine['folder'],'trace.txt').read_text('utf8').splitlines()]
 weights=[[r['blend']['y'] for r in rows if r['cue']==i] for i in (33,34,35)]
 a,z,test=weights
 assert a[0]==0 and a[-1]==z[0]==.5 and z[-1]==1
 assert all(a<=b for a,b in zip(a+z,(a+z)[1:]))
 assert len(test)==299 and set(test[:149])=={0,1} and len(set(test[149:]))==150
 shots={str(n):sha(qa/f'encoded-{n}.png') for n in (1535,2388,4569,5356,6617,7452,7859,8079,8572)}
 stages=[
 dict(sources=[sha(P/'trials/020-source-notes.json'),pins['compare.json'],sha(b/'pilot.json'),rec['capture']['sha256'],rec['panels']['sha256'],engine['trace']],
  observations='A09에서 빛이 처음 닿는 곳, 격자 크기와 거리, 미리 저장한 조명과 시간 변화가 이어진다. 등대 첫 시험은 울타리 아래가 잘리고 시점이 바뀔 때 빛이 화면을 가렸다. 22번에서 게임 속 건물까지의 거리는 알 수 없다.',
  actions='게임의 그늘에서 시작해 항구에서 두 점을 비교했다. 카메라를 기울이고 조명이 다시 나타나는 때를 늦췄다. 건물 위쪽이라고 표시하고, 밤으로 바뀌는 연출의 의도는 추측하지 않았다. 같은 등대에 그림자를 즉시 교체한 경우와 두 장을 섞은 경우를 뒀다.',
  recheck='A09 열 구간과 결과를 나란히 대조했다. 빨간 점까지 7.70m 중 4.36m에서 울타리가 가리고 민트 점은 보인다. 64칸에 각각 8m와 32m를 담은 두 격자, 배가 움직일 때 추가한 그림자와 네 방향 마스크를 확인했다. 33번의 끝과 34번의 시작은 반씩 섞인다. 35번 전반의 비중은 두 값, 후반은 150개 값이다.',
  comparison=report['referenceMap'],gameWindows=report['sourceWindows'],engineNotes=rec['engineReview']),
 dict(sources=[rec['blindSha'],pins['levels.json'],pins['monitor.json'],sha(P/'trials/020-speech.json')],
  observations='처음 37개를 듣고 발음과 어미를 다듬었다. 두 번째 녹음에서 10번의 21.60초짜리 후보는 반복과 잡음이 남았는데도 어미 자동 검사를 통과했다.',
  actions='18개 대사를 수정한 뒤 10번 후보를 따로 제외하고 같은 의미로 4.24초짜리 설명을 다시 읽었다. 19개의 기존 원음과 대응하는 단어 자료는 보존했다. 실제 단어 시작 19곳에서 한영 자막을 추가로 나눴다.',
  recheck='최종 스테레오에서 만든 확인용 음원을 16구간으로 나눠 끝까지 들었다. 10번에서 울타리 뒤의 바닥과 빨간 점이 들리고 반복이 사라졌다. 세 번째와 마지막 질문·답변에서 작아지는 말끝, 칸 수와 네 방향을 말하는 부분도 음악 위에서 들린다. 통합 −16.52 LUFS, 최대 −1.87 dBTP다. 두 파일의 디코딩 오디오는 확인용 원본과 일치한다.',
  listenedStarts=monitor['starts'],maxSeconds=10,decodedAudio=doc['audio']),
 dict(sources=[validation,doc['captioned'],doc['clean'],doc['encodedSha'],pins['proof.jpg'],pins['subtitles.json']],
  observations='첫 자막에서 게임 이름이 두 줄로 갈렸다. 두 번째 실험은 같은 자리를 확대해 칸 수가 바뀌는 장면이 길다.',
  actions='게임 표기를 Z-A로 맞추고 한 줄로 정리했다. 같은 구도에서 비교할 모서리에 원을 두고 네 칸으로 나뉘는 작은 그림을 추가했다. 375픽셀 표본의 노란 칸, 두 거리, 배의 화살표, 네 방향과 비율 막대, 실제 게임 화면의 표지와 제목을 확인했다.',
  recheck='실제 시각 872개와 Unity 8,276장을 이어 각 9,148장, 152.47초다. 편집 전 Unity에는 같은 이웃이 549쌍이고 그중 14번의 격자 설명은 최장 270쌍이다. 두 판본을 모두 디코딩해 각 168개 지점에서 구도와 글자를 대조했다. 한영 자막 56구간과 음악 크레딧, 로컬 링크와 해시를 확인했다. 실시간 재생이나 사람 승인은 포함하지 않는다.',
  reducedSamples=shots)]
 release_local(validation,stages)
if __name__=='__main__':run()
