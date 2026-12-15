"""Publish episode 064 only into the local review packet after the viewer and media checks."""
from package064 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '49e771d69846d8bfe387f3322b7f30008cf96b6813678400f67ecf5c166c9dd7', 'validation.json': '96a8dd782b51c860d3571792ff7c1d216dad03a6058ebcf6a9732807e76a1248', 'mix-readback/audit.json': '7167b01f77d16ccdce7fb8ccd24407799af6c8a7960c7e7d57d971b166c64743', 'compare.json': 'ea8e87b67a600f2e772ccb8993288039185e5334b2b45b72d8a875469d738071', 'levels.json': '4583b23c51e7a61a73e9a93dccc5b038f997adf6cfa62ad270700a1786c6c5b4', 'subtitles.json': 'abb1ca2d8e1aec019bba65acc4c0c9b91f39817fecb6a5f2840cd14c8bf7e28e', 'compare.jpg': '5d1ff69d155dd5cfc4ca1a0fd88a49cddaded7476c9631573dfcc774188391de', 'continuity.json': '59325ad46d7680bf2b2aeec5c3978cf446df74425a01d8b229ca8bf1255f5774'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/064-viewer-check.json'
 assert sha(viewer)=='0364d78df4531742b13c26f9d5f8c189a91bfe71dc81ffa8884b06209565042e'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='1df9ab1d024098d1d08fd79144307494a4f04ac1b8f8a911c62657fcae4776f2'
 assert doc['files']['clean.mp4']=='f36dbf61a81f83199c7838e3a45caf6e74962352128ed30fffec244fac05cced'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('064-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2,7,17,20,25,27,31,37,47,53,54,55,58,59,61,62,63,69]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8232 and cut['frames']==10002
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[4]['prior']==61 and marks[4]['cached']==62
  assert marks[23]['light']==1 and marks[24]['light']==-1
  assert marks[59]['baseMs']==10 and marks[59]['prepMs']==18 and marks[59]['drawMs']==10
  assert marks[60]['prior']==59 and marks[61]['cached']==61
  assert marks[67]['view']==9 and marks[71]['view']==10
  assert cut['motionFrames']==8232 and cut['colorSamples']==5964
  assert cut['projectedSamples']==8232==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='ecfe8ec80c22586b7b3cb89b5667eb7e45e42e3ef3972882691af2462f26b324'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'064/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10002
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
 assert len(shots)==74 and len(continuity['readings'])==74 and len(continuity['joins'])==73
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,75))
 shotFile=P/'trials/064-reference-shots.json'
 assert sha(shotFile)=='f6d0fa7f9ffea4f3771abfe453b66788e0003cfd00365a4eea742456cb557f0a'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/064-reference-listening.json')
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
 assert len(runs)==17 and {i for run in runs for i in run['cues']}==set(range(1,75))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/064-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작 B02의 셰이더 준비 질문을 몬스터 헌터 와일즈의 설치 직후 대기와 연결했다. 물방울 하나가 첫 실행에서만 멈칫하는 이유를 따라간다.',
   actions='물빛과 수면의 움직임으로 정점과 픽셀의 차이를 설명하고 같은 잎을 그리는 두 카드의 명령을 비교했다. 벤치마크 장면으로 게임 내부 구현이나 성능을 단정하지 않았다.',
   recheck='참고작 17구간과 74줄을 대조했다. 실황 여섯 구간의 1,770개 프레임과 부분 확대는 같은 시각이다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='기기별로 명령이 다르다면 개발사가 미리 준비할 수 있는 부분과 사용자 장치에서 준비할 부분을 구분해야 한다.',
   actions='두 드라이버에 같은 입력을 보냈다. 저장한 결과가 맞는 경우와 조건이 달라진 경우를 비교했다. 10밀리초와 준비 시간을 포함한 28밀리초를 16.67밀리초 선에 맞췄다.',
   recheck='시험 촬영과 본촬영 498장을 대조했다. 자막본과 클린본에서 각각 시연 8,232프레임의 위치와 5,964개 색 표본을 확인했다. 시간 막대와 왼쪽 표시등을 독립적으로 검사했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='자동 인식이 이 예에서는을 이 예선은으로 적었다. 숫자와 영문 표기, 조사를 포함해 차이가 있던 18줄과 주변 발화를 대조했다.',
   actions='원음 13줄을 교체하고 나머지 61줄은 유지했다. 음악이 들어간 166.7초를 17구간으로 나눠 듣고 14구간을 다시 들었다. 영어 표현 13곳을 다듬었다.',
   recheck='문장 연결부 73곳의 음량 차이는 최대 1.188 dB였다. 양쪽 10,002프레임의 음성과 한영 자막 각 74개, 게임 표지와 설명 맨 끝 음악 출처를 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-064'):run()
