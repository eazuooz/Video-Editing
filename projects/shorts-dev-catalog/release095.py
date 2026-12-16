"""Publish episode 095 only into the local review packet after the viewer and media checks."""
from package095 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'b440466c5815a9fcc5b063d0ba1e28255eb6b3c6eeb49de7b69ba5d9bb4b8af0', 'validation.json': '9c0e72e8d7994c834255803bc95c8d6a2c537fbfa08ccf344b74eff021c56294', 'mix-readback/audit.json': 'f7053d9c9872b83a603006b37ff8ba35d696bdb5b998f7690eba62dfb675c9a3', 'compare.json': 'af522b1f48b1c9701a49250136e8b97ab7e7d14ce39299a32dbec9d05234d669', 'levels.json': '66aae77b4c149e787ad99ae7519a328f4b166f18f76e6b02a98fc3b110f5635b', 'subtitles.json': 'afec5590d3fc322ca3c44d4109aece7047bfdfada011ed596030429dadf22f4f', 'compare.jpg': '887ba95504d90aecb19403abecf3681cd452086ddd8685bab0d370609fa8f44c', 'continuity.json': '829b2dc501b77a8cdf8a92e524aa10c3f4ec9d4edaf36043249aef43b4affe30'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/095-viewer-check.json'
 assert sha(viewer)=='6a18ccd547a1cb2f8427f5cac68bc2166bee11e4ed0cb68f1d20f0194f6deaf3'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='c7c05b9a58f07b412ae0addc35b9c84cdc49ff92dd78f2af619b6cfbed430759'
 assert doc['files']['clean.mp4']=='93654f111e6c0806eb0b30deff432c6110095beb1ccd61c53ad95a25e0c56d6f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('095-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[12, 23, 25, 31, 32, 36, 38, 44, 50, 51, 52, 53, 61, 62, 69]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6898 and cut['frames']==7808
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert [marks[k]['east'][27] for k in (20,21,22)]==[1,2,3]
  assert marks[36]['hit']==[0,1,3] and marks[38]['hit']==[0,1,3]
  assert [marks[k]['count'] for k in (43,44,45,47,48)]==[0,0,16,16,64]
  assert [marks[k]['count'] for k in (52,53,58,62)]==[96,64,64,128]
  assert marks[52]['east']==marks[53]['east']==marks[62]['east']
  assert marks[64]['east'][27]==2 and marks[70]['east'][27]==3
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==6898 and cut['colorSamples']==41388
  assert cut['projectedSamples']==6898==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='a25bddad0c732bf92e048ab355548e74b9d022845ba51443a8d6de8f7c1e8973'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'095/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==7808
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=7807
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 13, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==70 and len(continuity['readings'])==70 and len(continuity['joins'])==69
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,71))
 shotFile=P/'trials/095-reference-shots.json'
 assert sha(shotFile)=='087fa8a688a4679d472b117921b7c168a4c52569caa92c254f018426e3aff530'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/095-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B39']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,71))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/095-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='차가 비키면 선이 다시 보인다. 가려진 흰색까지 계속 저장한 걸까?',
   actions='아스팔트 9의 파란 차와 도로를 직접 만든 여덟 줄 그림에서 한 점으로 좁히고 색이 바뀐 순서를 확인했다.',
   recheck='참고작의 16구간과 질문부터 반례까지 담은 70줄, 게임 여섯 구간과 시연 44개를 연결했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='보이는 그림이 같은데 저장 횟수가 다를까? 중간에 도로만 그린 그림도 필요하다면?',
   actions='한 점을 세 번 바꾸는 예에서 시작해 칩 밖으로 나간 횟수만 96회, 64회, 128회로 비교했다.',
   recheck='시험과 본 촬영 320장이 같았다. 두 영상 각각 6898개 시연 프레임에서 41388개 지점을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='저장 횟수와 전력은 다르다. 빛 처리와 목록 만들기, 압축은 앞의 계산에 들어 있지 않다.',
   actions='원음 28줄과 영어 45줄을 보완했다. 믹스의 접합 69곳과 숫자, 앞의, 밖에의 인식 차이를 확인했다. 게임명 표기를 바로잡았다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-095'):run()
