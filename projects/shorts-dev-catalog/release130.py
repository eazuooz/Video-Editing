"""Connect the observations to the actual finished pair, only after a complete single-player check."""
import hashlib
import sys

import board130 as board
from board130 import P, QA, PLAN_SHA, KEY, RECEIPT, VIEWER, read, require, sha
from package130 import check_audio, LISTEN, PIN

TRIALS = P/'trials'
MAP = TRIALS/'130-correspondence-v1.json'
STUDY = TRIALS/'130-reference-study.json'
ATTEMPT = QA/'player-playback.json.incomplete-1798647303209'
STAGES = ('viewer-question-and-answer','demonstration-counterexample','final-output-and-regression')


def review():
    board.sources()
    check_audio()
    files,sub,targets = board.package(PIN)
    playback = board.replay('player',PIN,files,targets)
    doc = read(QA/'decoded.json')
    require(len(doc['images'])==210 and all(sha(QA/k)==h for k,h in doc['images'].items()),
            'Decoded screen study changed')
    j = read(QA/'timeline.json')
    before = read(ATTEMPT)
    require(before['sha']==files['captioned.mp4'] and before['callbacks']==6931
            and before['dropped']==0 and before['decoded']==7063,'Check first playback')
    study = read(STUDY)
    require(sha(MAP)=='7008ae95f96519d2a72df8d3936cbe4fb6cdadd68e300b3f9a0828018ef1827b'
            and study['code']=='B84' and study['fullAudioReviewedByAssistant']
            and study['reference']['videoSeconds']==44.3
            and sha(QA/'reveal.json')=='5baeadd11f1f0030d9574c43534363307d53018b965094f61133be92c129a2d4'
            and sub[53]['en']=='It turned between updates.', 'Changed story revision')
    mapping = []
    start = 0
    for item in read(MAP)['reference']['correspondence']:
        a,b = item['firstCue'],item['lastCue']
        group = j['cues'][a-1:b]
        require(item['b84Sec'][0]==start and item['f60']==[group[0]['start'],group[-1]['start']+group[-1]['count']],
                'Boundaries changed')
        start = item['b84Sec'][1]
        mapping.append(dict(ref=item['b84Sec'],cutFrames=item['f60'],cues=list(range(a,b+1)),
                            sourceMeaning=item['ref'],revision=item['adapt']))
    require(start==44.3 and [i for m in mapping for i in m['cues']]==list(range(1,61)), 'Reference gap')
    checks = dict(
        clarity='문 뒤에 먼저 숨은 사람은 왜 맞았다고 느낄까? 누른 쪽이 본 25번과 서버에 입력이 도착한 34번을 두 줄로 구별했다.',
        criticalCaseCoverage='즉시 그리기, 중간 위치 채우기, 현재와 과거 판정에 이어 신호 지연, 기록 만료, 중간 방향 전환까지 비교했다.',
        requestedDelivery='게임명 제목, 카운터 스트라이크 2의 세 장면과 Unity 시연 18개, 게임 표지, 두 MP4, 한영 자막과 설명, 별도 재생 화면이 한 편에 연결된다.',
        minimumEffectiveChange='발음이 끊긴 두 장면만 다시 녹음했다. 질문보다 먼저 보이던 답 두 곳을 늦추고 영어 54번의 전송 간격 표현을 바로잡았다.',
        viewerExperience='375픽셀 화면에서 청록과 주황뿐 아니라 위아래 문구와 맞음·빗나감 기호로 비교할 수 있다. 마지막 흰 점은 작아 왼쪽 끝의 수치와 함께 보게 했다.',
        wholeStoryAndAlternatives='엄폐를 먼저 보여 주고 누른 사람과 숨은 사람의 입장을 뒤집었다. 모형이 설명하는 가능성과 게임 화면에서 확인할 수 있는 사실의 경계를 마지막에 짚었다.',
        defectTriageAndRegression='초기 재생에서 7,063장을 읽고도 표시 기록이 6,931건만 잡혔다. 브라우저의 기본 영상 가속을 복원한 뒤 같은 파일을 1배속으로 다시 검사했다.')
    tests = [
        dict(expect='정지와 이동을 구분할 수 있나?',seen='12번 그릴 때 8번 멈추던 줄이 한 구간 더 기다린 뒤 10cm씩 이동한다.'),
        dict(expect='판정 시점이 다르면 같은 점도 바뀌나?',seen='25번에서 중앙을 누르면 도착 때 9칸 차이가 난다. 90cm는 60cm의 한 배 반이다. 현재 판정은 빗나가고 25번 기록에서는 맞는다.'),
        dict(expect='엄폐 전후 시각은 어떻게 다른가?',seen='33번에 완전히 숨은 뒤 34번에서 도착해 25번을 확인한다. 아래쪽 현재 위치는 되돌리지 않는다.'),
        dict(expect='다음 신호가 늦을 때는?',seen='5093에서 아랫줄이 24번에 멈춘다. 5178에서 그 화면을 윗줄로 옮겼다. 5254까지 아랫줄에 질문이 남다가 5255에 24번 기록과 체크가 함께 보인다.'),
        dict(expect='기록을 찾을 수 없다면?',seen='38번에서 12칸 전은 26번이다. 6043에서 25번은 범위 밖이다.'),
        dict(expect='기록이 남아도 두 위치가 다른가?',seen='6757에서 흰 점 −40cm는 화면 왼쪽 끝 약 −43cm보다 안쪽이지만 기록의 왼쪽 끝 −30cm보다 바깥이다.')]
    passes = [
        dict(observations='참고작은 조준했는데 빗나가는 쪽의 질문으로 시작합니다. 벽 뒤에 숨은 쪽이 왜 늦게 맞았다고 느끼는지도 같은 원리로 설명할 수 있습니다.',
             actions='문 뒤로 사라지는 상대를 먼저 보여 주고, 누르는 사람과 숨는 사람이 각각 본 순간을 한 번씩 따라갔습니다.',
             recheck='참고작 44.3초의 화면 표본과 소리, 설명 순서를 본편의 대사 60개에 일곱 구간으로 연결했습니다. 실험의 수치는 자체 설정임을 밝혔습니다.'),
        dict(observations='이동 거리와 조회할 기록 번호가 질문 도중에 보였습니다. 방향을 바꾼 시점도 영어에서 더 정확하게 짚어야 했습니다.',
             actions='먼저 자로 거리를 가늠하게 하고, 질문이 끝난 뒤에 90cm와 조회 결과를 보여 줬습니다. 영어 자막은 두 위치 정보가 전송되는 사이에 방향을 바꿨다고 고쳤습니다.',
             recheck='2857에서 2858, 5254에서 5255로 넘어갈 때 답이 나타납니다. 기록이 없거나 방향이 바뀌면 같은 방식으로 판정할 수 없는 경우도 확인했습니다.'),
        dict(observations='두 장면의 말끝을 보완하고, 배경음이 섞인 뒤 숫자와 말끝이 제대로 들리는지 확인해야 했습니다.',
             actions='새로 녹음한 두 장면을 연결하고 완성본 소리를 겹치는 구간으로 나눠 모두 들었습니다. 자동 인식에서 숫자로 잘못 받아쓴 부분도 다시 들었습니다.',
             recheck=f'두 영상의 7,063프레임을 각각 검사했습니다. 별도 재생 화면에서 1배속으로 끝까지 재생했고 누락은 {playback["dropped"]}프레임입니다.')]
    paths = [STUDY,MAP,TRIALS/'130-preview-review-v1.json',TRIALS/'130-raw-listen-v1.json',LISTEN,
             QA/'reveal.json',QA/'decoded.json',QA/'mix-readback/audit.json',QA/'final-english.json',
             QA/'timeline.json',QA/'levels.json',ATTEMPT,QA/'player-playback.json']
    evidence = {str(p.relative_to(P) if p.is_relative_to(P) else p.relative_to(QA)).replace(chr(92),'/'):sha(p) for p in paths}
    viewer = dict(n=130,edition=KEY,plan=PLAN_SHA,viewerQuestion='숨고 나서 왜 맞은 것 같을까?',
        answer='입력이 도착했을 때 이미 가려졌어도, 누른 사람이 본 과거의 위치를 검사하면 맞을 수 있다.',
        checks=checks,tests=tests,passes=passes,evidence=evidence,holds=[],humanApproved=False,
        humanListening=False,uploaded=False,score=dict(comprehension=24,visualEvidence=19,direction=14,
        continuity=14,demonstration=10,accuracy=9,audioCaptions=5),
        limitations=read(LISTEN)['limitations'],assistantListening=True,
        continuousReferencePlayback=study['continuousReferencePlayback'],
        observedFrames=[172,1337,2767,2857,2858,3968,4367,5093,5178,5254,5255,6043,6757,6942,7062],
        choices='관찰 지점을 먼저 안내했다. 25번의 거리 설명이 끝나면 빗나감 표시를 먼저 보여 주고 26번에서 해설한다. 39~40번은 숨기 전 시점을 확인하는 이유를 직전 판정과 묶었다.')
    reports = []
    for i,row in enumerate(passes,1):
        indices = {1:[0,1,9],2:[1,2,5,8,6],3:[3,4,6,7,10,11,12]}[i]
        sources = [sha_bytes(viewer)]+[sha(paths[k]) for k in indices]
        r = dict({'pass':i},checkId=STAGES[i-1],status='pass',sources=sources,captionedSha=files['captioned.mp4'],
                 **row,realTimePlayback=False,userApproved=False)
        if i==1:
            r.update(comparison=mapping,sourceLabel='B84',gameWindows=read(board.COPY)['edits'],
                     continuousReferencePlayback=study['continuousReferencePlayback'],referenceAudio=study['reference']['sources']['audio'])
        reports.append(r)
    reviews = [dict({k:r[k] for k in ['pass','sources','captionedSha','observations','actions','recheck']},
                    evidenceSha=sha_bytes(r)) for r in reports]
    receipt = dict(n=130,planSha=PLAN_SHA,versionKey=KEY,version='v1 · 카운터 스트라이크 2 · 엄폐와 지연 보상',
        frames=7063,duration=7063/60,unityFrames=j['engineFrames'],unityImages=92,gameFrames=j['gameFrames'],
        title=read(board.COPY)['ko']['title'],reviews=reviews,files=files,holds=[],
        viewerPolicy='video-end-to-end-review-v1',voiceRevision=j['voice'],sound=read(QA/'levels.json')['final'],
        browserPlayback=dict(proof=playback['sha256'],automatic=True,frames=playback['decoded'],rate=1,
                             dropped=playback['dropped'],browserOutputMuted=True,callbacks=playback['callbacks']),
        audioReview='원음 19구간과 다시 녹음한 2구간을 연결했습니다. 완성본 전체를 나눠 들었고 음량은 −16.58 LUFS, 최대 피크는 −1.55 dBTP입니다.',
        visualReview='자막본과 클린본을 전 구간 자동 대조하고, 작은 화면에서 문과 엄폐물, 거리 표시와 기록을 표본 확인했습니다.',
        englishCorrections=read(QA/'final-english.json')['corrections'],realtimePlayback=False,
        humanListening=False,humanApproved=False,publicUseConfirmed=False,releaseApproved=False,
        assistantListening=True,localReviewOnly=True,uploaded=False)
    board.dashboard.check_review_evidence(receipt,reports,viewer,sha_bytes(viewer))
    return {VIEWER:viewer,**{QA.parent/f'pass-{i}.json':r for i,r in enumerate(reports,1)},RECEIPT:receipt}


def sha_bytes(doc):
    return hashlib.sha256(board.encode(doc)).hexdigest()


if __name__=='__main__':
    docs=review()
    pin=sha_bytes(docs[RECEIPT])
    print('130 receipt',pin)
    if len(sys.argv)>1:
        require(sys.argv[1:]==['--record',pin] and board.hashes(board.O)==read(board.PREVIOUS)['files'],
                'Check receipt or current PC board')
        require(all(not p.exists() or sha(p)==sha_bytes(d) for p,d in docs.items()),'Existing different review')
        for p,d in docs.items():
            if not p.exists():
                with p.open('xb') as f:
                    f.write(board.encode(d))
        board.deliverable(pin)
        print('130 review records verified')
