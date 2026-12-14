"""Publish episode 054 only into the local review packet after the viewer and media checks."""
from package054 import *

def run():
 report=check_master()
 pins={'validation.json': 'bed9cfe44a9b1bd20ce563c18880eb2a8191296cceb008de194fd11746cac197', 'mix-readback/audit.json': '64a20bf2e491deb3e528946b8a89bd9515ebece8d573472c6fa23000c3413f45', 'compare.json': '0db01409b9358da2d7661554f249506d95a570c9adbc47594db08bab86b43200', 'levels.json': 'e902dcd29c9a25816d57380461dfd279e73f7fc8ec632b50ae0d7e6c3272ee7f', 'subtitles.json': '4d0f435057be5af8b10906edc32b5f0806cfdc9dc4677325f9f2093db11593f4', 'compare.jpg': '1dbe815903f5d3ff9e8162d229a6e1b8552350e866990b0c8d1b2c4ec54e0638', 'continuity.json': '4696d69edddd55b8d81e5be4fde07cd231234040225800885759417e4f9db76f'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/054-viewer-check.json'
 assert sha(viewer)=='07b2e3427e52cbcb01e159e0043c1309d221c4ec9c780a8cb642271e5698c6af'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='099cc7fa751002d93a65695e2a5e3a3cb2a853ee93cfc9edc8cf4a468dea2f53'
 assert doc['files']['clean.mp4']=='564e68d8c42a46e845f9c8f08ec0285cdc59375040b65ae8dd6f83ca1cbc5b71'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('054-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[3,5,7,8,9,10,11,17,18,19,22,26,27,33,35,38,42,43,44,46,47,50,51]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6682 and cut['frames']==9367
  marks=cut['landmarks']
  assert [marks[str(i)]['rgb'][0]for i in (4,5,33)]==[[253,253,0],[255,255,255],[0,0,0]]
  assert [[v[0] for v in marks[str(i)]['rgb']]for i in (19,22,28,44,48,51)]==[[152,255],[255,166],[255,255,230,23],[115,25],[255,239],[166]]
  assert cut['projectedSamples']==26728==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='b1eaa36aadd4805e47922c5821c664564152d8e8280fc3444673c9e2db0cc5a7'
 assert player['ended'] and player['decoded']==9367
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 24, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 9, 'accuracy': 9, 'audioCaptions': 5}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==53 and len(continuity['readings'])==53 and len(continuity['joins'])==52
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,54))
 shotFile=P/'trials/054-reference-shots.json'
 assert sha(shotFile)=='37e8d8ed8d05bf8266e98d07b716593fffd5ac0117a0726d3d72392c09f557de'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/054-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note']+' → '+pair['extension'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=row['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==20 and {i for run in runs for i in run['cues']}==set(range(1,54))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/054-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='세 빛이 겹치는 시작에서 색을 더하고 곱하는 방법과 밝은 배경의 한계, 스크린과 불투명도까지 A51의 전개와 대조했다.',
   actions='오리와 눈먼 숲에서 흰 귀와 나무, 어두운 몸통과 꽃을 확대했다. 종이등으로 같은 벽을 놓고 계산 방법만 바꿔서 비교했다.',
   recheck='17구간과 53문장을 연결하고 떨어진 장면은 나눠 표시했다. 실황 여섯 구간 2,685프레임의 시각을 검증했다. 원작의 화면 관찰과 예시 수식을 분리했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='단순히 빛을 더하기만 하면 해결되지 않는 밝은 바탕이 있다. 그림자가 묻힌 경우와 나무에 가린 경우를 따로 보여줘야 한다.',
   actions='테두리를 그리기 전과 후의 가운데를 비교하고, 스크린은 같은 크기의 열 칸으로 확대했다. 나무를 지난 뒤 몸통을 가리키고 고양이를 꽃 위에서 옮겼다.',
   recheck='시험 292장과 본촬영 원본이 일치했다. 두 판본 각각 시연 6,682프레임의 26,728곳을 대조했다. 중심은 흰색을 유지하고 바깥 테만 어두워진다. 스크린은 94, 반씩 섞으면 65다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 질문 뒤 쉼과 음량 변화, 계산에 들어가는 숫자, 자동 전사에서 태식이와 바늘이 나온 두 구간을 확인했다.',
   actions='세 차례 음성 일부를 보완했다. 완성 음성을 전부 듣고 자동 전사가 달랐던 23곳과 접합부를 13구간으로 다시 들었다.',
   recheck='셋이 겹치면, 반을 줄여도로 들린다. 각 9,367프레임과 자막 53쌍을 검사했다. 두 판본의 음성이 일치하며 52개 접합의 최대 차이는 1.546 dB였다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-054'):run()
