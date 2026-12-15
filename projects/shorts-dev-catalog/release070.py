"""Publish episode 070 only into the local review packet after the viewer and media checks."""
from package070 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'ab667d45087d88d3af715083a148dbd088fdcca0fa06b76ecadfe3283cfb18b6', 'validation.json': '9c5e6f1f4d83ddaaa137207118c7fe633cfda3fa90241d68ec2f88070680d855', 'mix-readback/audit.json': '3d5038548452137e37200a724391dc2da837de136f64711adbd8f5c46dca83e2', 'compare.json': '95aee4161e84e5538278f1c30ed2df831113697e8a1551895f55d67ca95c19f4', 'levels.json': '18e6de3b454de850b3cd6807515fb2c989d4f2d11bf6269c641443b19d7b1fd4', 'subtitles.json': 'a269242f23764a199f68f224918351c6c54a6c13baa73c64271276f81cb76ac8', 'compare.jpg': 'b6aac3f1e6443b3ccd96c0c5e98f36c58d2de15d7fb576822bf68cf3c2981dbe', 'continuity.json': 'a88841947ee9ef8a912587a97b815023ab59da773325ad2d926d0f2c73e9eb6c'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/070-viewer-check.json'
 assert sha(viewer)=='faea7295862b44dafe804af5a6a51b4399bcece0a5b8dfc2d0dee46ee07612ce'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='7e2e3737cfd9867bffd5869e4b092ea38c2e09fc8fc9c438316a4b9c7689306a'
 assert doc['files']['clean.mp4']=='3240f71850bd45da147ba0cef0f49b3a690d49698c01373fc1819da4f29c9df2'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('070-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[7, 8, 9, 13, 20, 30, 38, 61, 62, 64, 65, 70, 72, 77, 80]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8244 and cut['frames']==10006
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[9]['count']==marks[73]['count']==marks[76]['count']==256
  assert marks[13]['purple']==3 and marks[14]['green']==1
  assert round(marks[14]['distance'],2)==.13 and marks[15]['distance']==0
  assert marks[34]['reach']==2 and marks[23]['distance']<.5
  assert [round(marks[i]['distance']*100)for i in (43,44,45)]==[78,50,40]
  assert [marks[i]['green']for i in (50,52,55)]==[5,2,2]
  assert [marks[i]['distance']for i in (60,61,62)]==[1.,1.5,1.75]
  assert marks[77]['distance']>1.3 and marks[80]['distance']==.5
  assert cut['motionFrames']==8244 and cut['colorSamples']==370060
  assert cut['projectedSamples']==8244==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='e686f6990b99ea0a39ef6e15b960d3c5eb1e2b9910754bc13b1fc2976d6613d6'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'070/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10006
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
 shotFile=P/'trials/070-reference-shots.json'
 assert sha(shotFile)=='0c8b59aa6ed6f019c28d6b14009a9cd42ccaa7831256a306861b33bf043a1499'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/070-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B11']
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
 assert len(runs)==19 and {i for run in runs for i in run['cues']}==set(range(1,81))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/070-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='브로타토처럼 화면에 물체가 가득 차면 어느 쌍부터 검사하면 될까?',
   actions='실황에서 떼로 몰리는 장면을 같은 시각에 확대했다. 자체 코트에서 공 네 개를 둘씩 이어 보고 청소 로봇이 가까운 공을 고르는 이유를 풀었다.',
   recheck='참고작 16구간을 80문장에 대조했다. 실황 여섯 구간은 1,762프레임이다. 거리 검사와 시간은 직접 만든 공 실험에서 측정했다. 게임의 내부 방식이나 속도는 추정하지 않았다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='가까운 칸만 보면 모서리나 큰 공을 놓치지 않을까? 칸을 나누면 언제나 빠를까?',
   actions='대각선까지 아홉 칸을 보여 주고 반지름이 커지면 한 칸 더 찾았다. 같은 공 256개를 흩어 놓은 경우와 한곳에 모은 경우를 비교했다. 서로 붙어 보이는 중심점들은 15배 확대했다.',
   recheck='시험 촬영과 본촬영 608장이 일치했다. 두 영상에서 각각 시연 8,244프레임의 중심 370,060개를 확인했다. 흩어진 경우 32,640쌍 중 676쌍만 재도 같은 242쌍을 찾았다. 몰리면 전부 검사하고 칸을 만드는 시간도 든다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='접촉 직전 남은 틈이 0.0 cm로 반올림됐다. 내 칸은 네 칸으로도 들렸다.',
   actions='틈이 0.1 cm보다 작을 때는 미만이라고 적었다. 여길 포함해 아홉 칸으로 바꾸고 원음은 두 차례에 걸쳐 19곳과 4곳을 다듬었다. 영어 자막 15곳도 손봤다.',
   recheck='5,305프레임의 미세한 틈과 5,306프레임의 접촉을 구분했다. 166.77초를 17구간으로 나눠 듣고 15개 인식 차이를 포함한 12구간을 추가 청취했다. 수와 단위, 칸엔과 칸에는, 위에선과 위에서는, 잰과 젠의 표기 차이가 있다. 아홉 칸과 242쌍, 676번이 들린다. 66의 사라졌죠는 원음에서도 말끝이 짧아 단독과 음악을 넣은 상태로 다시 들었다. 80은 부족해요까지 들린다. 인접한 79곳의 평균 발화 음량 차이는 최대 1.20 dB다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-070'):run()
