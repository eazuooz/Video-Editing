"""Publish episode 051 only into the local review packet after the viewer and media checks."""
from package051 import *

def run():
 report=check_master()
 pins={'validation.json': '0d422337e6fff6a640d81eca5b07ed7169c4033bcfccd535c8b0d2af105a8716', 'mix-readback/audit.json': '8e6dbc611f1a6705a64a3f25995c48ca4fc2c3a193ab4650c861ec724d841453', 'compare.json': '801ccf720070e1fda835de1d7f1d4cf6ee2fb19d51b36e3d006b161b4c807f32', 'levels.json': '4065b0a4ecf351b76c654635f4b793ce0efdb69ebf2637022a071ab36e37f00c', 'subtitles.json': '3cf11604c6aea8c37cbc767080203533b1aa8b7ee1dcc82a31ebbef42eb68265', 'compare.jpg': '10edcd4f91f0f50623b11616ed33bc54cd444714468564a84c31682ab5934526', 'continuity.json': 'c39d6c33f320e54dd0968729a9d1c5ba77f2fe894df47004c55978b61e105d68'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/051-viewer-check.json'
 assert sha(viewer)=='bc9cc312efa7451be46b83779a38b5e34863dd111e1b2c29d2ba270afdc62344'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='5a84cd400af3637f29e10d0b469b278af2f772f92eece11d0d551aa91732b97e'
 assert doc['files']['clean.mp4']=='ca129ce899b11657f0c47f53f7298b56ac5755860d17c8d74ac15e0e75cfbf60'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('051-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2,15,19,32,42]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7516 and cut['frames']==9106
  landmarks=cut['landmarks']
  assert [landmarks[str(i)]['flood'] for i in [43,44,45]]==[28,28,137]
  for i in [46,47,48,49,50]:
   pose=landmarks[str(i)]
   assert pose['hasKey']==pose['gateOpen']==int(i>=49)
  assert cut['projectedSamples']==12662==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='978ac8401d1e5fc3558764afc724b570813cc708d4fece44c40ab68fca1e4e23'
 assert player['ended'] and player['decoded']==9106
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
 assert len(shots)==51 and len(continuity['readings'])==51 and len(continuity['joins'])==50
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,52))
 shotFile=P/'trials/051-reference-shots.json'
 assert sha(shotFile)=='25cffdb4cf9c13f45385e149d2f5d1d35330f77eb40db70b978279d20406674b'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/051-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=pair['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==56 and {i for run in runs for i in run['cues']}==set(range(1,52))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/051-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='두 참고작에서 방을 고르는 절차, 갈림길과 특수한 방, 문이 맞는 후보를 좁히고 통행을 확인하는 순서를 비교했다.',
   actions='엔터 더 건전의 원탁과 통로, 상자를 짚고 빵집 지하에서 문짝은 맞지만 두 길이 이어지지 않는 배치를 먼저 시험했다. 바닥에 놓인 물건과 열쇠까지 검사한다.',
   recheck='A46과 C43 각 17구간에 51문장을 연결했다. 실황 여섯 곳을 무음으로 원래 속도대로 1,590프레임 썼다. 방을 직접 만든다는 설명과 별도 실험의 규칙을 구분했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='처음 인물의 앞이 진행 방향과 달랐다. 작게 보니 상자가 눈에 띄지 않고 열쇠가 출구 깃발과 겹쳤다.',
   actions='몸과 발을 길에 맞춰 돌리고, 상자가 길을 막는 순간에 다가간다. 열쇠와 깃발을 띄워 놓고 열쇠를 얻으면 지나온 점의 색을 바꾼다.',
   recheck='재촬영한 시험 표본 227장과 본촬영이 일치했다. 판본별 시연 7,516프레임에서 12,662곳을 대조했다. 상자를 옮기자 칠한 바닥이 28칸에서 137칸으로 늘고 문은 열쇠를 얻은 뒤에만 열린다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='게임명과 갈림길, 양쪽 길이, 숫자의 전사 결과가 달랐다. 열쇠 위치를 옮기는 대사의 말끝과 바구니 다음 대사의 음량 차이를 점검했다.',
   actions='11문장을 다시 읽고 그중 48번은 한 차례 더 고쳤다. 혼합본을 끝까지 듣고 전사 차이 5개와 말끝을 포함한 9구간을 다시 들었다.',
   recheck='두 판본 각각 9,106프레임과 한영 자막 각 51개, 복호 음성의 일치를 확인했다. 50개 연결부 가운데 최대 차이는 0.895 dB였다. 양쪽끼리로 인식한 부분은 문맥에 따라 양쪽 길이로 남겼다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-051'):run()
