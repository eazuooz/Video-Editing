"""Publish episode 071 only into the local review packet after the viewer and media checks."""
from package071 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'ebe850c8d2e0e9a64d0ac8400e74f61ed3a85b65a924b34027aeb0edf4431ca5', 'validation.json': '811468a396599dad97ad41b3dab8870234431dc4328cbf3b46a9aab664638d2b', 'mix-readback/audit.json': '2d6da76107250f19271ff8f1eb768f32151d4d11ea8bf3d6432999899324c588', 'compare.json': '1f271e1fbf3c1f4a4f2349b0b4e5927e7c6cc61e18f85a326fd645a7564626eb', 'levels.json': 'e2ff9293743c931d08a0559f7f42c3425b8df12d87062ec1dbcd6baa5a541f3d', 'subtitles.json': '01b8c57e0600a0849609567ecaffaecb01f3ffba182c8c8388da694155ba5888', 'compare.jpg': '85210d00480211c0485165bac7ba1b32cb734338ab38f9d709a7bfcf0edff24f', 'continuity.json': '5d6f48d7754666a60b1413c4223d05b2c906d0e967e64b5535eb3e00d9ffd455'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/071-viewer-check.json'
 assert sha(viewer)=='b677324565eead686224e25632412e76c9e3fbeb6929885e1308a0585d01764b'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='a42af500ae4673f3f8a9aaa6e0619d2d55b387f22ce7f10f5332c394b8803d58'
 assert doc['files']['clean.mp4']=='cb0e81b00213a6ce31c476e19a3ad55a2d1f96e386ea63af0e8b0d78956cda4e'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('071-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5, 7, 8, 9, 10, 11, 32, 35, 36, 47, 51, 52, 53, 56, 57, 69]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8373 and cut['frames']==10047
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[3]['pitch']==90 and marks[5]['pitch']==17 and round(marks[5]['amount']*100)==69
  assert [marks[i]['step']for i in [8,9,10,32,47]]==[11,21,66,8,2]
  assert [round((marks[i]['spans'][1]-marks[i]['spans'][0])*100) for i in (18,19,23)]==[160,165,74]
  a,_,_,d=marks[42]['marks']
  assert .0576<a-d<.0577 and round(100*marks[46]['amount'])==27
  assert marks[37]['count']==2 and marks[38]['count']==3
  assert [round(marks[i]['amount']*100)for i in [53,56,59,61]]==[0,5,0,5]
  assert marks[61]['marks'][6:9]==[1.,0.,0.]
  assert marks[67]['flags']==1 and marks[71]['flags']==0
  assert [marks[i]['step'] for i in [76,77,80]]==[0,1,1]
  assert cut['motionFrames']==8373 and cut['colorSamples']==32113
  assert cut['projectedSamples']==8373==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='fd0f0201f730e8ae90bce439d1f969c39edb28bb3caf20556ac335db36601110'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'071/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10047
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
 assert len(shots)==80 and len(continuity['readings'])==80 and len(continuity['joins'])==79
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,81))
 shotFile=P/'trials/071-reference-shots-final.json'
 assert sha(shotFile)=='365c1b2ec81f497620562c98045659bf2eafbfa88dde22b0824a4d940c6bcac9'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/071-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==[note.replace('얇은 종이가','두께 1.4 cm의 판이')for note in plan['refmap']['B12']]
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
 assert len(runs)==14 and {i for run in runs for i in run['cues']}==set(range(1,81))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/071-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='로켓 리그에서 차와 공이 화면에 겹쳤다면 두 물체가 정말 닿았을까?',
   actions='옆에서 보면 69 cm 떨어진 두 상자를 위에서 먼저 봤다. 먼 쌍을 제외하는 이유를 하나씩 짝지어 보였다.',
   recheck='참고작 14구간과 전체 80문장을 대조했다. 로켓 리그 실황 여섯 구간 1,674프레임과 Unity 창고 실험의 관찰 범위를 분리했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='경계가 겹치는 두 짐 사이로 어떻게 얇은 판이 지나갈까?',
   actions='두 상자를 위에서 보고 자에 칠한 범위 사이를 6배 확대했다. 공은 두 중심 사이 거리로 접촉, 겹침, 밀어낸 뒤를 구별했다.',
   recheck='시험 촬영 590장이 일치했다. 두 영상에서 각각 시연 8,373프레임의 중심 32,113개를 검사했다. 66쌍 중 후보 여덟 쌍이 남고 두 쌍이 실제로 닿았다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='1,225쌍과 정밀 검사를 발음할 때 숫자와 용어가 불분명했다. 기울어진 짐 사이의 판과 막히면 안 되는 통로가 작은 화면에서 잘 보여야 한다.',
   actions='원음은 20개, 다음에 5개를 다듬었다. 정밀 검사는 화면에 원래 용어를 남겼다. 판은 위에서 보며 옆 통로와 뒤쪽 벽을 따로 표시했다. 영어 자막 문장 연결을 바로잡았다.',
   recheck='화면에서 1.4 cm 두께와 약 5.8 cm 틈을 볼 수 있다. 벽을 세 부분으로 나누면 입구로 들어가 안쪽 벽에서 멈춘다. 167.45초를 17구간으로 나눠 듣고 인식 차이 16곳과 수정 발화를 포함해 16구간을 추가 청취했다. 10의 세면, 11의 쉰 개면 천이백이십오 쌍, 36의 비스듬한, 69의 이은 선이 들린다. 숫자와 센티미터가 발화대로 전달된다. 45의 좌우 앞 숨과 55의 말끝을 확인했고 62의 정밀 검사와 80의 결정합니다까지 또렷하다. 79곳의 인접 발화 평균 음량 차이는 최대 1.786 dB다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-071'):run()
