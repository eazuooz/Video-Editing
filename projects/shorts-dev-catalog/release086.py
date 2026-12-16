"""Publish episode 086 only into the local review packet after the viewer and media checks."""
from package086 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '98fe22eec2a638f7b0b565956ecabdb3992065897327985fdc123f3b3358f7dd', 'validation.json': 'ff0b0432dc053e2313f675869350b3302d9a89d94b55c352aabfc26b2d8394cc', 'mix-readback/audit.json': 'f2be60311e7d548d1ac8a1b8f1ad5c238ed3847e9e2a27c6be3c78b6af339cd9', 'compare.json': '68eeae7e4315e08035836214b329b3416f6bdb3c1dc40013d40c9b50e07c256c', 'levels.json': 'f1b978544e173a50af8404b4c3d556a165a9a79f9a75596b41002f71e82c8756', 'subtitles.json': '3ac83ebd7e8b74718b9419bdaa3d71d4dff96f2891e3ac0051c373624cac7451', 'compare.jpg': 'ba73dce793f62a280d7d988dfd4d25ecdc91dc633bfed0424d9f02daa26374cf', 'continuity.json': '38206c1056cdb98d5713129757008f35686d48116e436f69fca03f63da8d3eaa', 'flags.json': '5ab8f00071e0ceee31c7a02c95f59d529c691768d16f67060eb7ac717a76ba90'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/086-viewer-check.json'
 assert sha(viewer)=='d52b4d2a6fb2d4ab9f797a7330e070b7b846a1410fff75562f67eed45ad81e4e'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='e20efefc964c0da3e2fb9990ee98a66ef4a5d0c146d73107fa3a11ba40bc7d1d'
 assert doc['files']['clean.mp4']=='8f02c32e9420b8bb3cc8d961d4df3e8c774cee1f9b49ad7757d2d252e6f2eab7'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('086-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[3, 11, 17, 26, 30, 35, 37, 40, 42, 44, 45, 46, 47, 49, 52, 62, 70, 75]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6856 and cut['frames']==7840
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[3]['carts']==20
  assert marks[15]['step']==109 and marks[16]['step']==15
  assert marks[19]['arrows']==1 and marks[21]['arrows']==108
  assert marks[22]['step']==1 and marks[26]['step']==15
  assert marks[35]['step']==1940 and marks[35]['active']==20
  assert marks[37]['step']==109 and marks[40]['checks']==330
  assert marks[51]['carts']==marks[53]['carts']==2
  assert marks[59]['step']==14 and marks[59]['arrows']==108
  assert marks[61]['active']==109 and marks[62]['active']==54
  assert marks[65]['carts']==1 and marks[68]['step']==2
  assert marks[70]['step']==109 and marks[75]['checks']==330
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  flags=read(qa/'flags.json')
  assert sha(qa/'flags.json')==v['evidence']['flagEvidence']
  assert sha(P/'patches086.py')==flags['impl']
  review=flags['cuts'][variant]
  assert review['sha256']==sha(qa/(variant+'-flags.png')) and review['video']==cut['file']
  assert review['metrics']==sha(qa/(variant+'-audit.json'))
  assert [row[1]for row in cut['rawFlags']]==review['samples']==[a[0]for a in review['readings']]
  assert {r[0] for r in cut['rawFlags']}=={32,33,34,35}
  assert len(review['worstAtEachPosition'])==20 and review['maxShift']<1.5 and .65<review['minRatio']<=review['maxRatio']<1.2
  assert cut['motionFrames']==6856 and cut['colorSamples']==13098
  assert cut['projectedSamples']==6856==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='eb6f4ffc6728b32d153aed67385dcc06bbb8ca22dbecf53756b9a89944a399e1'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'086/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==7840
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=7839
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==75 and len(continuity['readings'])==75 and len(continuity['joins'])==74
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,76))
 shotFile=P/'trials/086-reference-shots.json'
 assert sha(shotFile)=='91d2dbe5fbe53cbfabc48044a4681ff453f0ddd9959a53bd481279fdc40ea725'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/086-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B28']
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
 assert len(runs)==14 and {i for run in runs for i in run['cues']}==set(range(1,76))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/086-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='한곳에 모이는 사람들이 모두 따로 길을 검색해야 할까?',
   actions='일꾼이 건물을 돌아가는 장면에서 수레가 벽을 돌아가는 장면으로 옮긴다. 창고에서 값을 퍼뜨려 열다섯이 열넷으로 줄어드는 쪽을 찾았다.',
   recheck='참고작 14구간에 75줄을 대응했다. 게임 장면 여섯 곳과 Unity 시연 34개로 길찾기와 이동 차례를 구별한다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='지도를 함께 쓰면 한 칸에 수레 두 대가 동시에 들어가도 될까?',
   actions='먼저 들어간 파란 수레와 기다리는 노란 수레를 나누었다. 문이 닫히면 왼쪽 화살표를 지우고 창고 옆 수레 한 대만 있을 때도 비교했다.',
   recheck='개별 탐색은 1,940번, 공유 탐색은 109번이다. 별도로 330번 전진했다. 시험 촬영 345장이 일치했다. 두 영상 각각 6,856프레임에서 13,098곳을 비교했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='기병 한 명과 이백 명의 지도 계산 시간과 조정 시간 합계를 다른 색으로 구분했다. 노란 수레와 도착점도 확대해 확인했다.',
   actions='음성 18줄을 보수하고 그중 5줄, 마지막 한 줄을 차례로 다시 녹음했다. 영어 자막 54줄을 다듬고 한글과 시각을 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-086'):run()
