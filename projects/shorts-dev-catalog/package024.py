"""Connect a locally verified 024 cut after three recorded comparisons. Preserve prior cuts."""
from verify024 import *
import edit024 as e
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
 assert len(split())==57 and all(sha(dest/k)==v for k,v in encoded['files'].items())
 cr=read(D/'game'/plan['clip']/'evidence.json')
 for variant in ('captioned','clean'):
  f=qa/(variant+'-audit.json');a=read(f)
  assert sha(f)==check[variant] and a['file']==check['files'][variant+'.mp4']
  assert abs(a['duration']-(8222/60))<.001 and a['frames']==8222 and len(a['checks'])==171
  assert a['sheet']==sha(qa/(variant+'-decoded.jpg'))
  assert not a['captionMismatch'] and a['decodedAudio']==check['audio']
 for token in ['ko','en']:
  t=(dest/f'description.{token}.txt').read_text('utf8')
  assert cr['url'] in t and cr['author'] in t and all(source(k)['url'] in t for k in ('A13',))
  assert t.rstrip().endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  assert sha(dest/(token+'.srt'))==encoded['files'][token+'.srt']
 with Image.open(dest/'cover.jpg') as im:im.load();assert im.size==(1080,1920)
 folder=O/'024';folder.mkdir(exist_ok=True)
 for name,digest in check['files'].items():
  file=folder/name
  if not file.exists():
   with (dest/name).open('rb') as a,file.open('xb') as dst:shutil.copyfileobj(a,dst)
  assert sha(file)==digest
 page='<html lang="ko"><meta charset="utf-8"><title>마인크래프트 · 로컬 검수</title><body style="background:#111821;color:white;text-align:center;font:16px Malgun Gothic"><h2>'+html.escape(e.plan['title'])+'</h2><video style="height:72vh;max-width:97%" preload="metadata" controls src="'+(folder/'captioned.mp4').as_uri()+'" poster="'+(folder/'cover.jpg').as_uri()+'"></video><p>137.033초 · 파일 및 음성 대조 완료 · 사용자 검수 전</p>'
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
 assert key=='975f2b08ce14151c'
 report=read(qa/'compare.json')
 assert report['sheet']==sha(qa/'compare.jpg') and report['result']==sha(dest/'captioned.mp4')
 assert report['original']=={k:sha(refs/source(k)['local']) for k in ('A13',)}
 assert rec['reviewed']==list(range(1,35))
 assert sha(b/'pilot.json')==read(P/'trials/024.json')['pilotSha'] and read(b/'pilot.json')['originalPilotPlan']==plan['priorPlanSha']
 assert len(engine['hashes'])==3132 and len(game['frames'])==len(set(r['sourcePts'] for r in game['frames']))==1454
 assert sha(P/'rush024.py')==game['impl']
 assert engine['shown']==6768 and engine['inputs']['timing']==rec['timing']['sha256']
 assert all(a['sourcePts']<z['sourcePts'] for a,z in zip(game['frames'],game['frames'][1:]))
 assert all(len(r['sourcePts'])==r['count'] for r in timeline['cues'] if r['shot'].startswith('G'))
 assert engine['shown']+len(game['frames'])==timeline['frames']
 for win in report['sourceWindows']:
  assert win['scale']=='1/15360' and win['lastPts']-win['firstPts']==256*(win['last']-win['first'])
 assert sha(Path(engine['folder']).with_suffix('.csv'))==engine['trace']
 assert len(stages)==3 and all(len(s['sources'])>=3 for s in stages)
 folder,files=stage()
 stages[-1]['files']=files
 summary=[]
 for i,row in enumerate(stages,1):
  record={'pass':i,'captionedSha':files['captioned.mp4'],**row,'realTimePlayback':False,'userApproved':False}
  f=e.b/f'pass-{i}.json';proof(f,record)
  summary.append({**{k:record[k] for k in ['pass','sources','observations','actions','recheck','captionedSha']},'evidenceSha':sha(f)})
 d=dict(n=24,planSha=e.h,title=(folder/'title.ko.txt').read_text('utf8').strip(),duration=8222/60,version='v1 · 산의 높이와 동굴 단면, 지표 한 점과 그 아래 두 경계',reviews=summary,holds=[],files=files,frames=8222,unityFrames=6768,unityImages=3132,gameFrames=1454,
  browserPlayback=dict(proof=sha(qa/'player-playback.json'),automatic=True,rate=1,frames=8222,dropped=0,browserOutputMuted=True),
  versionKey=key,viewerPolicy='video-end-to-end-review-v1',humanListening=False,publicUseConfirmed=False,
  sound=read(qa/'levels.json')['final'],audioReview='원음 및 전체 믹스 분할 청취 · 디코딩 오디오 일치',visualReview='전 프레임 자동검사 · 화면 표본 대조',humanApproved=False,realtimePlayback=False,releaseApproved=False,uploaded=False)
 proof(P/'delivery/024.json',d);print('Local packet',sha(P/'delivery/024.json'))


def check_master():
 check_inputs()
 assert h=='8f932d1cdeb19a0f78f8f42a9d180de21920eae38fa2f10ffd95bc0fe5e245fb'
 assert sha(P/'trials/024-assembly-source.json')=='b264d0c4b100a614f379384e67bae011415772d0bdd0beeeee301e9ea10479b9'
 assert sha(P/'trials/024-source-notes.json')=='ebf14fb0bcc68fd90456d4e02a5bce7d51b800d20b5cc92a0b31dddd01148a83'
 assert sha(P/'trials/024-viewer-check.json')=='874d5ad011dbc28ec238c9e054ea149e01d727aa1f78c3a1170a7df681aa1082'
 assert sha(b/rec['grid']['path'])==rec['grid']['sha256']
 assert len(read(b/rec['grid']['path'])['samples'])==46
 assert engine['inputs']['plan']==h and engine['inputs']['pilot']['plan']==plan['priorPlanSha']
 voice=read(P/'trials/024-voice-gate.json')
 assert voice['reviewed']==list(range(1,35)) and not voice['holds']
 assert rec['rawSamples']==3116161 and list(map(len,voice['retakes']))==[7,1,1]
 notes=read(P/'trials/024-source-notes.json')
 assert notes['proof']==read(b/'reference-survey.json')['A13']
 assert notes['proof']['transcript']==sha(Q/'reference/asr/A13.json')
 assert [x['intent'] for x in notes['order']]==plan['refmap']['A13']
 assert sha(b/read(P/'trials/024.json')['proof'])==read(P/'trials/024.json')['sha256']
 assert e.key=='975f2b08ce14151c'
 assert read(qa/'encoded.json')['annotation']==sha(P/'grid024.py')==rec['gridSource']
 assert sha(qa/'proof.jpg')=='8e8e96ddac49a383e779ca68f051217ecc0ad390d0ab69721e786a64dbd5db05'
 assert sha(qa/'listen-24k.wav')=='34896dad9a5d0f0acad9ee2cfdfe8968ab55d25b42ca76eb0b003aa492c1e74c'
 assert read(qa/'levels.json')['frames']==8222*800
 seg=split()
 for lang in ['ko','en']:
  lines=(dest/(lang+'.srt')).read_text('utf8').strip().split('\n\n')
  assert len(lines)==len(seg)==57
  for i,(l,sub) in enumerate(zip(lines,seg,strict=True),1):
   assert l.splitlines()==[str(i),stamp(sub['start'])+' --> '+stamp(sub['end']),sub[lang]]
 assert len(game['frames'])==1454 and len(game['previews'])==49
 for k in ('captioned','clean'):
  a=read(qa/(k+'-audit.json'))
  assert a['overhangMarked']==94 and all(x<z for x,z in zip(a['anchorMax'],[6,10,6],strict=True))
  assert 0<=a['decodedSamples']-6577600<1024
 audit=read(qa/'mix-readback/audit.json')
 assert all(sha(qa/'mix-readback'/n)==v for n,v in audit['files'].items())
 assert audit['audio']==read(qa/'levels.json')['aac'] and audit['copy']==sha(qa/'listen-24k.wav')
 assert len(audit['records'])==34 and audit['records'][-1]['frames'][-1]==8222
 assert audit['method']==sha(P/'mix024.py')
 report=read(qa/'compare.json')
 assert len(report['referenceMap'])==9 and len(report['sourceWindows'])==4
 assert report['cut']==game['decision'] and len(notes['sound']['starts'])==8
 assert (report['sourceWindows'][-1]['first'],report['sourceWindows'][-1]['last'])==(7885,8221)
 return report

def playback(mode):
 assert mode in ('player','board','continuous')
 method=P/('probe024.cjs' if mode=='player' else f'probe024-{mode}.cjs')
 version='' if mode=='player' else '-'+sha(O/'review.html')[:16]
 path=qa/(mode+version+'-playback.json')
 digest=read(qa/'validation.json')['files']['captioned.mp4']
 if not path.exists():
  if mode=='player':
   check_master()
   stage()
  subprocess.run(['node',str(method),str(D),mode],check=True,timeout=195)
 doc=read(path)
 assert doc['sha']==digest==sha(O/'024/captioned.mp4') and doc['method']==sha(method)
 assert doc['source']==sha(O/('024/player.html' if mode=='player' else 'review.html'))
 assert doc['mode']==mode and doc['rate']==1 and doc['audioBytes']>0
 print(mode,sha(path))
 return doc

def run():
 report=check_master()
 pins={
  'validation.json':'af5370e2740f26217ebe0b805c485fd08b50d420c408de86c1647bd893f8a553',
  'mix-readback/audit.json':'7cc94ac158adafca3fca103611ba3cbb50c5a3a84e3eb5409412516d583208fb',
  'compare.json':'c73c3a20282e72bd4a587d209bcb12b15ff97d8a8ef88f421feb71256aad2900',
  'levels.json':'b78aaab1dde50395b89fb73cd716df16a38dc14ed38eff8bf5a5116d07f87235',
  'subtitles.json':'0b77290fcedb9c2d2f02fa73f02867b473fe99d80c166975a82a37226d663c75',
  'compare.jpg':'885bcefe84e069f26d59433671d3330bef3bdf0355ab4218e671215c5299c268'}
 for name,value in pins.items():assert sha(qa/name)==value
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='35cc3c4881474b56e6fd984bff9ec9cf67556f37bd93becc9f3fbdcbdb8c9812'
 assert doc['files']['clean.mp4']=='717a7a61ff3d5405c3572f295d25813185bf66d10e848121c5aa266806b7ea3f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('024-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2,4,5,15,22,23,31,32]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='d97c7a7ecdf7aa51593c79d3180193f1bf88af0de4da475c05e2d2bbf56b58dd'
 assert player['ended'] and player['decoded']==8222 and player['dropped']==0
 shots={f.name:sha(f) for f in (qa/f'encoded-{n}.png' for n in (92,4639,5289,5443,6654,6838,8117))}
 for name in shots:
  with Image.open(qa/name)as im:assert im.width==375
 scores=dict(comprehension=24,visualEvidence=18,direction=13,continuity=14,demonstration=10,accuracy=9,audioCaptions=4)
 policy=read(R/'shared/publishing/video-production-control.json')['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/024-source-notes.json'),sha(b/'reference-survey.json'),sha(P/'trials/024-viewer-check.json'),rec['panels']['sha256'],pins['compare.json']],
   observations='물가 오른쪽 언덕을 봐도 동굴은 보이지 않는다. 나무만 보고 지형의 높이가 정해진다고 생각하거나, 지표 높이를 알면 땅속도 알 수 있다고 생각하기 쉽다.',
   actions='실제 지상 화면으로 질문을 던졌다. Unity에서 같은 위치에 나무를 두고 왼쪽 굴곡만 줄였다. 다음에는 지표의 점을 고정하고 아래만 비웠다. 예전 해안선과 1.18 지형을 구분했다.',
   recheck='참고작 아홉 구간을 발화 34개와 대조했다. 4,639번 프레임에서 왼쪽 숲만 낮아진다. 5,289번에서 같은 세로선에 지표·천장·바닥이 따로 보인다. 마지막에는 다른 산으로 돌아와 지표만으로 속을 알 수 없다고 답한다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json']],
   observations='경계 칸을 나누기만 해도 해안이 굽는지, 더 낮은 통로에도 꼭 물이 차야 하는지 비교가 필요했다. 13번 음성은 뒤쪽 음량이 떨어졌다.',
   actions='배는 그대로 두고 경계 한 칸을 뺀 뒤 반대편에는 한 칸을 더했다. 같은 단면에 서로 다른 수위를 놓았다. 발화 일곱 곳을 새로 녹음하고, 그중 13번은 두 차례 더 다듬어 모래와 강을 서로 다른 색으로 짚었다.',
   recheck='칸을 작게 나눠도 네모는 남는다. 땅과 바다를 바꾼 뒤에만 테두리가 변한다. 6,838번에서 왼쪽 물과 오른쪽 마른 통로가 보인다. 13번의 모래사장과 강이 모두 들린다. 맞힐과 마칠, 비탈을의 연음, 조사와 어미 차이는 자동 인식 기록에 남겼다.',
   listenedStarts=list(range(0,131,10)),maxSeconds=10,recheckedStarts=[2,11,43,50,77,87,106,119.5,127.03],
   autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='완성본에서 추출한 24kHz 모노 사본을 나눠 전부 들었다. 발화별 음성 활성 구간은 −20.26~−16.53 dBFS다. 비탈을 따라 올라간다는 대사와 마지막 정답까지 반주 위로 들린다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='오른쪽으로 돌출한 바위가 배경에 묻힐 수 있고, 짧은 영어 자막 구간에서 읽을 양이 많았다.',
   actions='돌출한 모서리에 94프레임 동안 원을 표시했다. 영어 자막 10곳을 줄여 가장 빠른 구간을 초당 20자 이내로 맞췄다. 실제 게임 화면 5,400번을 표지로 골랐다.',
   recheck='두 판본을 각각 8,222프레임 디코딩하고 171지점씩 화면을 대조했다. 375픽셀에서 바위, 지표와 천장, 물과 마른 통로가 표식이나 자막에 덮이지 않는다. 한영 자막 각 57개, 제목과 설명 끝 음악 표기를 확인했다. 두 판본의 오디오가 일치하고 −16.46 LUFS, −1.65 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations='브라우저의 전 구간 1배속 자동 재생은 음소거로 확인했다. 화면은 표본을 검토하고 소리는 따로 나눠 들었다. 사람의 실시간 연속 시청, 공개 이용 확인과 게시 승인은 별도다.')]
 release_local(validation,stages)

if __name__=='__main__':
 if len(sys.argv)==1:
  with reserve('release-local-024'):run()
 elif sys.argv[1:] in (['player'],['board'],['continuous']):
  with reserve('review-024'):playback(sys.argv[1])
 else:raise SystemExit('Expected player, board or continuous')
