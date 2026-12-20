"""Compare B49 observations to the local sky experiment without assuming either game's implementation."""
from PIL import ImageDraw
import layout103 as layout
from series import P,Q,read,sha

ROOT = Q/'103'
LISTENED = P/'trials/103-reference-listening.json'
CONTACT = P/'trials/103-contact-study.json'
PLAN = P/'plans/103.json'
TIMING = ROOT/'timing-689921a61987e6d49f50-3ad7ecd0e0b6.json'
HASHES = {
    PLAN:'638afbbd582c955909dc26ebf6257d8b81f623c5f2822fb5e5445ebc60b132cf',
    CONTACT:'992ea141fb4193259c44ed4be8739e72e50f8e433f14dd968385a479dbbccb64',
    LISTENED:'4a1ee4fd4bdb35a534f6e412d73d60da4f1d1e55ffb3ee28de019439f0b4a05c',
    TIMING:'87de3e0fabe6acd1572c6293cdc955ac2a130142eaf8d2fae42d2820bb63391a',
}
# The chapter line is above the footage. Both editions have exactly the same
# picture area, narration and tile. Introduce each name alongside its meaning.
CAPTIONS = (
    (9, 11, 'D2', '셰이더가 정하는 한 화소의 색'),
    (23, 26, 'D4', '대기 산란  ·  햇빛이 흩어져요'),
    (27, 31, 'D4', '레이 마칭  ·  선을 따라 한 걸음씩'),
    (39, 43, 'D6', '스카이박스에 그림을 고정하면?'),
    (44, 46, 'D7', '높이마다 하늘색을 다시 계산하면?'),
)
# Reference order, local cue intervals, representative local cue, explanation.
# Links are instructional comparisons. They are never source edits.
LINKS = (
    (1, 1, 1, '로켓이 아직 파란 하늘에 있는 모습을 기억한다.'),
    (2, 4, 2, '고도 숫자를 짐작하지 않고 위쪽과 파란 띠를 따라간다.'),
    (39, 40, 40, '배경을 보는 방향이 같을 때 그림 한 장으로 충분할지 묻는다.'),
    (41, 42, 42, '카메라가 함께 오르는 두 화면에서 지평선의 위치를 찾는다.'),
    (43, 43, 43, '같은 화각에서 아래쪽만 고도 2 km의 하늘색으로 고정한다.'),
    (9, 14, 11, '흰 원 한 칸의 색부터 정한다. 위쪽 선에는 공기가 없다.'),
    (18, 29, 29, '어디서 햇빛이 들어오는지 먼저 설명하고 선 위의 점에서 빛을 모은다.'),
    (30, 31, 31, '차례대로 더한 빛과 오른쪽 네모의 최종 색을 연결한다.'),
    (44, 50, 48, '같은 방향에서 고도만 바꾸고 공기의 양과 남은 경로를 구분한다.'),
    (5, 8, 7, '처음부터 둥근 지표를 쓴다. 땅과 공기층의 경계를 따로 가리킨다.'),
    (15, 17, 16, '제자리에 둔 카메라에서 노란 마름모로 향하는 시선을 더한다.'),
    (32, 34, 33, '시선을 더 내리면 지표에 가로막힌다. 공기만 지날 때와 구별한다.'),
    (35, 38, 37, '표면을 스치는 선과 지평선 바로 위의 파란 띠를 짝짓는다.'),
    (51, 55, 55, '상승과 함께 내려가던 경계를 다시 보고 게임 장면에서 두 색을 찾는다.'),
)


def chapter(cue):
    for first,last,shot,words in CAPTIONS:
        if first<=cue['id']<=last:
            if cue['shot']!=shot:
                raise ValueError('Section timing changed')
            return words
    return layout.sections[cue['shot']]


def label(cue, sub):
    tile = layout.label(cue, sub)
    words = chapter(cue)
    if words != layout.sections[cue['shot']]:
        draw = ImageDraw.Draw(tile)
        draw.rectangle((0,300,1079,388),fill='black')
        if layout.text(draw,540,345,words,41,layout.mint,884)<40:
            raise ValueError('Recheck phone width')
    return tile


def coverage(job, reference):
    cues = job['cues']
    edges = reference['edges']['B49']
    items = reference['timing']['B49']
    assert edges[0]==0 and len(edges)==len(LINKS)+1
    assert [c['id'] for c in cues]==list(range(1,56))
    assert cues[0]['start']==0 and cues[-1]['start']+cues[-1]['count']==job['frames']==6327
    assert all(c['start']+c['count']==d['start'] for c,d in zip(cues,cues[1:]))
    result = []
    for j,((first,last,example,explanation),line) in enumerate(zip(LINKS,items,strict=True)):
        ids = list(range(first,last+1))
        assert example in ids and edges[j]<edges[j+1]
        cue = cues[example-1]
        frames = [[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']] for i in ids]
        result.append(dict(source='B49',ref=edges[j:j+2],cues=ids,cutFrames=frames,note=line,
                           extension=explanation,frame=cue['start']+cue['count']*3//4,
                           sample=(edges[j]+edges[j+1])/2,chapter=chapter(cue)))
    assert sorted(i for item in result for i in item['cues'])==list(range(1,56))
    return result


def checked():
    if not __debug__ or any(sha(f)!=key for f,key in HASHES.items()):
        raise ValueError('Check the 103 revision and its sources')
    ref = read(LISTENED)
    study = read(CONTACT)
    job = read(TIMING)
    plan = read(PLAN)
    assert job['plan']==sha(PLAN) and job['fullFrameLog']==study['fullFrameLog']
    assert job['study']==sha(CONTACT) and ref['survey']==sha(ROOT/'reference-survey.json')
    assert ref['fullAudioReviewedByAssistant'] and ref['refs']==['B49']
    assert not study['humanApproved'] and study['localReviewOnly']
    for line,cue in zip(plan['lines'],job['cues'],strict=True):
        assert (line['id'],line['shot'])==(cue['id'],cue['shot'])
        chapter(cue)
    return coverage(job,ref)
