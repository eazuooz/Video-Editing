"""Publish episode 069 only into the local review packet after the viewer and media checks."""
from package069 import *

def run():
 report=check_master()
 encoded=read(qa/'encoded.json')
 assert encoded['remux']==sha(P/'remux069.py') and len(encoded['streamCopy'])==2
 assert encoded['musicDip']==[44.6,45.0,45.48,46.07]
 pins={'en-recheck.json': 'c6ff59958e3d5d82b9c53994fc88aaf26d9d8816efcd906888f90d439fd17e15', 'validation.json': '1c7c02e7845558ebdd58bf2e096f26a17a16d87f10d3d72a1ed7132cec40403c', 'mix-readback/audit.json': '27939b89627a583ef9971d6bd073f094562bd9262e183eaf7af071c831bbe482', 'compare.json': '65fc16b5f8133f30a201bd4650d4daaadbb4d7a1abf3f6d6ee972b7c967ed652', 'levels.json': 'f78b022c122a3d0eb7f4c47eb03ce0dc1171e0436162c1ac6e452866d85c0623', 'subtitles.json': '5c165f9f48b656ccc33c9a219804b39a43de661fdd06ae07bb1c00af89a799cc', 'compare.jpg': 'b46e23d9ea1dc2e648753d553dd4ba8078c08331404eb38a012a0a2552485e4b', 'continuity.json': 'fce319c10a656a106bd2e7417ba8882dfc98670dd2417771b9350cc8119ab8f2'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/069-viewer-check.json'
 assert sha(viewer)=='3cd3207088ab3dd1eed1bf398a193bc6ae1ed65d27186cf3669db6bc152ff221'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='cf3ab7976d44749f997ea7c6ef73966ae75d81a42c2d712504195c4e544a9284'
 assert doc['files']['clean.mp4']=='245ef5062f7e45effd6c9246481b13d423d0706063b7e09f025a86394360284f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('069-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[7, 8, 11, 13, 15, 22, 23, 54, 56, 60]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6822 and cut['frames']==8412
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[5]['clock']==16 and marks[5]['status']=='got' and not marks[5]['linked']
  assert marks[18]['clock']==20 and marks[18]['weight']==1
  assert marks[23]['status']=='early' and not marks[25]['visible']
  assert marks[28]['clock']==17 and marks[28]['linked'] and marks[29]['status']=='late'
  assert (marks[37]['lane'],marks[38]['lane'])==(2,0)
  assert marks[51]['weight']<marks[52]['weight']<marks[53]['weight']==1
  assert marks[56]['clock']==16 and marks[56]['linked']
  assert not marks[64]['linked'] and marks[67]['linked']
  assert cut['motionFrames']==6822 and cut['colorSamples']==99061
  assert cut['projectedSamples']==6822==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='89b4dff4e3e1080d4910208b65d44bc04aeb0a5666ede7bc37de66d1f8daed81'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(dest/'en.srt')==sha(O/'069/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8412
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 5}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==67 and len(continuity['readings'])==67 and len(continuity['joins'])==66
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,68))
 shotFile=P/'trials/069-reference-shots.json'
 assert sha(shotFile)=='3c774f17a37157f0932556359502c8a730e4aa3a94e2edd7b2d8c5e7829e1c84'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/069-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B10']
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  label=' + '.join(dict.fromkeys(entry['shot'] for entry in row['cuts']))
  assert (pair['ref'],label+' · '+pair['note']+' → '+pair['extension'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=row['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==14 and {i for run in runs for i in run['cues']}==set(range(1,68))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/069-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='실황에 파란빛이 뜬 순간이 버튼을 누른 순간인지 화면만으로 알 수 있을까?',
   actions='같은 장면의 전체와 확대를 나란히 두고 별도의 유니티 공 받기 시연에 시계를 달았다. 버튼을 누르는 때와 손이 다 올라오는 때를 분리했다.',
   recheck='참고작 14구간과 67문장을 대조했다. 실황은 여섯 구간 1,590프레임이며 여덟 칸은 자체 실험의 설정이다. 실제 게임의 내부 입력 시점은 화면만으로 알 수 없다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='손이 올라올 때까지 기다리는 경우와 공의 도착 높이가 달라질 때는 결과가 어떻게 달라질까?',
   actions='입력 10과 도착 16을 고정했다. 손이 20에 완성되면 놓친다. 남은 여섯 칸과 높이를 미리 계산해 세 자세 중 하나로 이어 주니 16에서 공과 손이 함께 도착한다.',
   recheck='시험 촬영과 본촬영 603장이 일치했다. 두 파일 각각 6,822프레임에서 표식 좌표와 색상 표본 99,061개를 대조했다. 도착 17은 성공, 한 칸 뒤인 18은 실패다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='시연 인물의 시선이 바닥으로 향했다. 23번의 공도 첫소리는 음악과 겹쳐 봉도로도 들렸다.',
   actions='목과 눈의 기본 각도를 보정하고 손과 공의 틈을 점선으로 표시했다. 영어 자막 일곱 곳을 다듬었다. 마지막으로 44.60~46.07초에 걸쳐 배경 음악만 완만하게 내렸다 복원했다.',
   recheck='두 영상의 원래 영상 패킷과 시각이 모두 일치했다. 음성 및 효과음 샘플을 유지하고 수정본을 다시 들었다. 140.2초를 두 버전 모두 15구간으로 나눠 들었다. 수정본에서는 10개의 인식 차이를 포함해 여덟 구간을 다시 들었다. 23의 공도는 수정 후 인식과 귀로 모두 확인했다. 식스와 숫자, 패리와 페리, 예요와 에요에 표기 차이가 있다. 21의 말끝이 작지만 잡힌다면요까지 들린다. 60은 누른과 누르는이 비슷하게 들리며 61과 67은 어미가 짧아도 시간과 만나죠까지 들린다. 66개 연결부 사이 평균 발화 음량 차이의 최댓값은 1.277 dB다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-069'):run()
