"""Publish episode 090 only into the local review packet after the viewer and media checks."""
from package090 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '8e8ad7b7d32d706acc100bdb8dfea3f537656c25e3c2424705c63566aef79b67', 'validation.json': '4c29698031016dafa1961ca966c61caead6c9d7dc3f69fc245edb5075ee500e4', 'mix-readback/audit.json': '549d7f2a5f3b65f087953bd438c1d5398249a701e65e9c809f2afff7a0fe9f8b', 'compare.json': '67fc3ff18f93380258d56f1393e3a36ff04ce390436a21c0c108f9f3c25873e1', 'levels.json': '05084ed73539b4e7ffc005625dc868e378759e38a93f1fd6221422d651cf7277', 'subtitles.json': '1d6ad6fc023f43e1ad1cbb9b6c3007fb56344f2a5254473c38993926324e6d70', 'compare.jpg': '70a9c9a5cea0bf9be14bf215b8a6b6295827186dc9d34257b33ec25c388b4dbb', 'continuity.json': '9f490776a35ba94fc79d1c982b87cc6b7fd2c8c59769ff8d0aaa193e18b93bb7'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/090-viewer-check.json'
 assert sha(viewer)=='d26c3b03ea79b0a3d6e97f8864a0b836da28fda7e14614e12ac12b5bb3cf719d'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='63a20a7af934483dc81caabfad91979fbfc4fe5999e25541e1a161a5e5b06368'
 assert doc['files']['clean.mp4']=='44ed713dde37e85db4cf06bd3312e0ef163baaaabbaf8bd20e8ce2edaacd57ed'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('090-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[7, 12, 35, 36, 37, 43, 44, 47, 55, 64, 73, 77, 78]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7301 and cut['frames']==8285
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[12]['wall']==1 and marks[12]['bpush']==marks[12]['ypush']>0
  assert marks[48]['wall']==0 and marks[52]['wall']==1
  assert marks[48]['bpush']==marks[52]['bpush']==marks[52]['ypush']>0
  assert marks[63]['bpush']==marks[64]['bpush']==0
  assert marks[64]['ypush']>marks[63]['ypush']>0
  assert marks[67]['flow'][0]<0<marks[68]['flow'][0]<marks[71]['flow'][0]
  assert marks[68]['flow'][1]>marks[70]['flow'][1]>0
  assert marks[78]['step']==106 and marks[79]['wallZ']==1.9
  assert marks[82]['flow']==marks[71]['flow'] and marks[82]['bpush']==0<marks[82]['ypush']
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  review=read(qa/'flags.json')
  assert sha(qa/'flags.json')==v['evidence']['flagReview']=='fa6dcce903c26be88384a69a718291af20b0a33034e51cfd85678f3b20769176'
  assert review['impl']==sha(P/'patches090.py')
  rev=review['cuts'][variant]
  assert rev['metrics']==sha(qa/(variant+'-audit.json')) and rev['video']==cut['file']
  assert rev['sha256']==sha(qa/(variant+'-flags.png'))
  assert rev['samples']==[r[1]for r in cut['rawFlags']]==[227,231,232,395,396,397,398,400]
  assert all(r[3:5]==[529,338] and r[-2:]==[0,0] and r[-3]>.99 for r in rev['readings'])
  assert cut['motionFrames']==7301 and cut['colorSamples']==43806
  assert cut['projectedSamples']==7301==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='e431472a1469016015e5b48c23fdf627195209729724a6a73685b3582f669530'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'090/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8285
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8284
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
 assert len(shots)==82 and len(continuity['readings'])==82 and len(continuity['joins'])==81
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,83))
 shotFile=P/'trials/090-reference-shots.json'
 assert sha(shotFile)=='1d90af072e72e350cc8465f8f0c51a25e9dd710a426ce209e3b4202d661c254a'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/090-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B33']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,83))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/090-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='송풍기에서 거리가 같은 두 잎 중 어느 쪽만 움직여야 할까?',
   actions='위쳐 3에서 밀밭을 본 뒤 직접 만든 시연에서 두 잎을 똑같이 4m에 놓고 파란 잎 앞에만 벽을 세웠다.',
   recheck='참고작 16구간과 해설 82줄, 실황 여섯 구간과 시연 49개를 대조했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='무엇이 밀밭을 파도처럼 보이게 하고, 벽 뒤에 어떻게 바람을 보낼까?',
   actions='잎이 휘기 시작하는 때만 늦췄다. 송풍기에서 보이는 범위와 바람이 돌아가는 지도를 분리해 보여 줬다.',
   recheck='시험과 본 촬영이 380장 일치했다. 두 영상 각각 시연 7301프레임 43806지점을 확인했다. 색 차이 8곳의 밀 줄기와 파란 원을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='벽을 움직이면 미리 저장한 길이 어긋난다는 점까지 보이는지 확인했다.',
   actions='여섯 번째 실황을 다시 잡았다. 31줄을 고치고 여섯 줄을 더 다듬었다. 믹스 전 구간과 인식 차이 13곳, 81개 연결부와 영문 자막 25줄 수정본도 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-090'):run()
