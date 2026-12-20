"""Edit only the measured V2 attic and two reviewed silent gameplay shots."""
from pathlib import Path
import sys

from PIL import Image
import catalog_edit as cut
import film110 as film
import guide110 as guide
from score110 import index_at,samples
import rush110 as rush
from series import P, Q, W, read, sha

N=110
GATE=film.GATE
CAPTURE=Q/'110/capture-film110-b7126502c3fd25ee-ede012b70153.json'
CAPTURE_SHA='72d71035275d42841131f9e236a49d3fb3e56b645c00fad0784693cd9ebda347'
SCRIPTS=(*film.SOURCES,'edit110.py','test_edit110.py','guide110.py','score110.py','rush110.py','gameview110.py',
         'select110.py','survey110.py','lock110.py','rush100.py','cue100.py',
         'trials/110-observation-v2.json','trials/110-voice-source-v1.json')
TITLE=('마인크래프트 절벽 틈,','허공에 빛줄기가 보이는 이유')
QUESTIONS={
    'G1':'절벽 사이에 뭐가 보이세요?',
    'D1':'나무통은 밝은데 빛줄기는 어디 있죠?',
    'D2':'먼지만 넣으면 어떻게 될까요?',
    'D3':'카메라가 보는 길을 따라가 볼까요?',
    'D4':'어느 점까지 햇빛이 닿을까요?',
    'D5':'이 중 눈까지 온 빛은 얼마나 될까요?',
    'D6':'창 한가운데를 막으면?',
    'G2':'화면 밖에 해가 있어도 빛이 보일까요?',
    'D7':'창이 보이면 두 방식은 어떻게 다를까요?',
    'D8':'창이 사라져도 어느 쪽 빛이 남을까요?',
    'D9':'모든 화소를 따로 계산해야 할까요?',
    'D10':'판자는 있는데 왜 그늘이 없죠?',
    'D11':'같은 판자, 더 촘촘히 살피면?',
    'D12':'이번엔 판자를 정말로 빼면?',
}
DETAILS={
    8:'노란 점에서 눈으로 오는 빛을 보세요',
    11:'파란 고리 안의 한 점을 골라 볼게요',
    14:'6 m ÷ 0.5 m = 12칸',
    17:'왼쪽에서 네 번째 선을 보세요',
    22:'아래의 노란 막대 여섯 개를 더해요',
    23:'한 칸씩 전진하는 레이 마칭',
    26:'아까 노란 점 여섯 개는 어떻게 됐죠?',
    37:'창이 사라진 뒤 양쪽을 비교하세요',
    40:'아래쪽 두 고리 안을 비교하세요',
    44:'100만 화소 × 12번 = 1,200만 번',
    45:'가로 × 세로 × 깊이',
    49:'점 사이에 판자가 있어요',
    50:'판자 안에 점이 하나라도 있나요?',
    51:'위아래의 밝기만 섞은 결과예요',
    53:'그늘 속 파란 점을 보세요',
    55:'8줄에서 64줄로 늘린 대가',
    57:'판자가 사라진 자리를 보세요',
    59:'처음 보이지 않던 빛의 길이 보여요',
}
REACTIONS={2:'puzzled',59:'relief'}
BREAKS={13:'파란 선은 카메라에서',15:'각 칸의 가운데에서',19:'창을 지난 햇빛은',
        34:'왼쪽은 화면에 보이는',35:'한 점에서 해 쪽으로',39:'왼쪽은 더할 흰 점이 없어',
        45:'그래서 시야를',46:'깊이별로 그때까지 더한',47:'이웃한 화소들이',
        50:'그늘이 밝은 두 줄 사이에',52:'이번엔 세로만',57:'이번엔 아까와 달리'}
SHORT={
    'The wall blocks the first three.':'A wall blocks rays 1–3.',
    'More scatters before it gets here.':'More scatters on the way here.',
    'see the sun near the peak?':'see the sun up top?',
    'Why is it still on the right?':'Why is the right lit?',
    'What if the cells are too big?':'If cells are too big?',
}


def label(c,sub):
    i=c['id']
    return cut.label(TITLE,DETAILS.get(i,QUESTIONS[c['shot']]),sub['ko'],BREAKS.get(i),REACTIONS.get(i))


def capture_check(job,review):
    data=film.flight._pinned(CAPTURE,CAPTURE_SHA)
    spec,target,_,_,origins,pilot=film.inputs()
    assert data['n']==110 and data['config']==spec and data['inputs']==review
    assert data['origins']==[list(o) for o in origins] and data['geometry']==pilot['geometry']
    assert len(data['hashes'])==data['nativeImages']==job['nativeImages']==1074
    assert len(data['newChecks'])==966 and data['probeCount']==5370 and data['shown']==job['engineFrames']
    for k,path in [('new',target),('pilot',W/film.FIRST)]:
        assert data['folders'][k]==path.as_posix() and sha(path/'trace.csv')==data['traces'][k]
    for index in range(1074):
        film.frame_path(data,index)
    return data


def inputs():
    scripts=cut.check_sources(N,SCRIPTS)
    review=film.raw110.verify()
    job=film.flight.reviewed()
    capture=capture_check(job,review)
    root,file,meta,rows,_=rush.prepare()
    rush.verify(root,file,meta,rows)
    assert meta['timing']==review['timing'] and meta['voiceGate']==review['gate']==sha(GATE)
    assert not meta['publicApproved'] and not meta['decision']['originalAudio']
    assert len(rows)==564 and job['frames']==len(rows)+capture['shown']==8712
    plan=read(P/'plans/110.json')
    assert ' '.join(TITLE)==plan['title'].split(' #')[0] and set(QUESTIONS)=={k['shot'] for k in plan['lines']}
    pins=dict(n=N,plan=job['plan'],voice=job['voice'],timing=review['timing'],capture=CAPTURE_SHA,
              panels=sha(file),voiceGate=sha(GATE),listening=review,music=sha(cut.M),sources=scripts)
    return plan,job,capture,read(file),pins


def material(edition,c,n):
    j=n-c['start']
    assert 0<=j<c['count']
    if 'sourcePts' in c:
        row=edition.gameIndex[n]
        assert row['id']==c['id'] and row['sourcePts']==c['sourcePts'][j]
        assert row['shot']==c['shot'] and row['sourceIndex']==c['sourceOffset']+j
        file=Path(edition.game['base'])/row['file']
        assert sha(file)==row['sha256']
        with Image.open(file) as src:
            assert src.size==(984,984)
            return src.convert('RGB')
    assert n not in edition.gameIndex
    index=index_at(c,j,edition.poses)
    with Image.open(film.frame_path(edition.engine,index)) as src:
        return guide.panel(src,edition.poses[index])


if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('preview','inspection','mix','encode'):
        raise SystemExit('Expected preview | mix | inspection | encode')
    cut.Edition(sys.modules[__name__]).main(sys.argv[1])
