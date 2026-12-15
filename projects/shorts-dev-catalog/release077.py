"""Publish episode 077 only into the local review packet after the viewer and media checks."""
from package077 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '8a4eeaf51c6675641d407f2905c5111de06f35089d54736e5381a14fe2519968', 'validation.json': '266dfce786dd11a235eb53120337fbdf5b17c012b8a52b13f7cee7e2d5ee309d', 'mix-readback/audit.json': 'ccd04ea61c5725b4d5608c70e0384350a584de001816117ca2caca66bb4af2ee', 'compare.json': '36da8373bf4989e91d1825df982d410ad8b9ebf7d7ffb8a873da04453317bc78', 'levels.json': '095189c0285a34ad3c4a5516de51326348f2ac298d309891d51e237c7075aebb', 'subtitles.json': '3ef7fc88aa813f35b6613847586d08e4bd040d4551b0ac36c7bc3af4db39c97a', 'compare.jpg': '923825b2b7502c5ce0b2a4ecd5c65a07bf7a9605726b539ff2de2f5028fbc371', 'continuity.json': '509d020b5f28e90a59032413a28649483c427180605d6eb9efd96557d64c3e34'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/077-viewer-check.json'
 assert sha(viewer)=='59a2523b7a738a0ac62f4f099665a78bca6d8cc73d235b8816eb903b5bef96a4'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='2f743c27ba244fd54561b602ff880aab0b05ee07e94940c327121889bfce644f'
 assert doc['files']['clean.mp4']=='a96c6f5281f26934994599aad6f3cb1a4d25541755e608f71c930b0664cf764a'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('077-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1, 3, 6, 10, 11, 14, 23, 27, 35, 43, 60, 61, 65, 68, 73, 75, 76, 79, 81, 82, 83, 84, 85, 86, 88, 89]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7974 and cut['frames']==9677
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  def data(i):return marks[i]['stats']
  assert data(6)==data(89) and data(6)[:2]==[100,10]
  assert data(12)[:2]==[7,6] and data(13)[2]>data(12)[2]
  assert data(19)[0]>.2 and data(22)==[14,28]
  assert abs(sum(data(25)[1:4])-1)<1e-6 and data(30)[1]==100
  assert data(33)==[100,6] and data(40)[1]>data(44)[1]>0
  assert data(50)[:2]==[53,47]
  assert data(55)[0]==data(57)[0]==75 and data(55)[1:]!=data(57)[4:]
  assert data(58)[1]>1.02 and data(59)==[0,1]
  assert data(61)==[100,600] and data(68)==[10,60]
  assert data(72)[:2]==[40,44] and data(72)[2]==data(72)[3]>0
  assert data(75)==[100,10,600,60]
  assert data(82)==[56,560000] and data(83)==[60]
  assert abs(data(84)[0]-1000/60)<1e-6 and data(86)[1:]==[3.8,.228]
  assert cut['motionFrames']==7974 and cut['colorSamples']==30456
  assert cut['projectedSamples']==7974==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='7dce9b12526a3ba8bd7090f8062960f69bb1b08e15956b386cbecb283ca6a662'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'077/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==9677
 assert [k for k,_ in player['events']]==['playing','pause','ended']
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
 assert len(shots)==89 and len(continuity['readings'])==89 and len(continuity['joins'])==88
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,90))
 shotFile=P/'trials/077-reference-shots.json'
 assert sha(shotFile)=='f393246c83499a5b9ec2c25ef104b36fcfaeb2d724d2f3f344feb004506eda4c'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/077-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B18']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,90))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/077-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='목이 멈췄는데 갈기 끝은 왜 계속 움직일까? 모든 가닥의 움직임을 따로 풀어야 할까?',
   actions='여섯 구간의 위쳐 3 실황을 같은 순간의 확대로 보강했다. 유니티에서 한 가닥을 만들고 목 위에 심은 뒤 움직임을 나눠 쓰는 과정을 보여 줬다.',
   recheck='참고작의 16구간을 89개 대사와 연결했다. 실황은 원본 60fps의 1,703장을 한 번씩 썼다. 56만 가닥과 3.8밀리초는 참고작의 실험값으로 한정했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='뿌리와 끝은 무엇이 다를까? 가이드만 계산하면 그리기도 열 배 빨라질까?',
   actions='전체를 붙든 경우와 뿌리만 붙든 경우를 비교했다. 이웃한 가이드의 이동량을 더할 때 간격 계산은 한 차례당 600번에서 60번으로 줄지만 그리는 가닥은 그대로다.',
   recheck='시험 촬영 625장이 본촬영과 일치했다. 자막본과 클린본 각각 시연 7,974프레임의 30,456개 지점을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='표식과 발화가 일치하는지, 작은 화면에서도 백분율이 읽히는지 확인했다.',
   actions='22개 발화를 바꾸고 그중 5개를 한 번 더 손봤다. 빗살과 약 23% 두 문구를 고치고 영어 자막 27줄을 원래 시간에 맞춰 줄였다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-077'):run()
