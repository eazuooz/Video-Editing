"""Bind reviewed semantic actions to actual whole ASR words, never text-time interpolation."""
from pathlib import Path
import json,re,sys
HERE=Path(__file__).resolve().parent
LOCKROOT=HERE/'source-clarity-v2'
sys.path.insert(0,str(HERE.parent.parent))
from make_approved_voice_v2 import read,save,sha
from reviewed_words import apply_reviews
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')

# Phrase ends are selected teaching actions. Timing comes only from source ASR.
SPECS={
'19':dict(end='피하는 선택까지',one=[('것뿐입니다',.24),('열어 보죠',.43),('갈 수 있습니다',.88),('된 겁니다',.99)],three=[('동굴을 먼저 찾고',.40),('다음에는',.59),('오른쪽 건물로 가 보세요',.92),('다른 탐험이 이어집니다',.98)],labels=[['정면 길만 남은 상황','양쪽 우회로 열기','적을 지나 새 장소로'],['왼쪽 동굴부터 방문','출발점으로 돌아오기','오른쪽 건물도 탐험']],beats=['강한 적을 꼭 지금 이겨야 할까?','같은 적 유지 · 양쪽 길만 열기','막힌 곳은 준비한 뒤 다시 오기','동굴과 건물로 이어지는 두 우회로','우회가 넓은 세계의 발견으로 이어진다']),
'22':dict(end='순서를 바꾸니',one=[('같은 갈림길에 세워 보죠',.06),('왼쪽 유적을 먼저 찾고',.45),('오른쪽 탑부터 갑니다',.78),('다음 목적지가 달라집니다',.99)],three=[('반대편 장소까지',.15),('방문하게 해 보세요',.91),('발견 순서는 서로 다릅니다',.98)],labels=[['노랑과 파랑 · 같은 갈림길','노랑은 왼쪽 유적부터','파랑은 오른쪽 탑부터'],['각자 먼저 찾은 장소','반대편 장소까지 방문','같은 장소 · 서로 다른 순서']],beats=['친구와 첫 경험이 다른 이유','같은 세계에서 다른 첫 목적지','경로와 속도를 직접 정하는 자유','반대편까지 가도 발견 순서는 다르다','내가 고른 길이 나의 모험을 만든다']),
'23':dict(end='같은 변경을 이해하고',one=[('통로를 넓히자',.37),('캐릭터의 이동과',.60),('적의 접근이 함께 달라집니다',.81),('다시 확인해야 합니다',.99)],three=[('변경 내용을 보내고',.25),('문제 위치를 짚습니다',.43),('다시 이동시켜',.74),('카메라까지 확인합니다',.96)],labels=[['공유된 벽의 폭 변경','캐릭터 이동 확인','적의 접근과 시야 확인'],['변경 내용을 두 담당자에게','같은 변경 위치 확인','다시 이동하며 카메라 검수']],beats=['벽 하나의 변경이 다른 작업에도 영향','통로를 넓힌 뒤 움직임과 시야 확인','이메일·전화·화상 대화를 회사 전체로','변경 공유 → 같은 화면 → 재시험','소통의 결과는 같은 변경을 이해하는 것']),
'25':dict(end='다음 시도에 쓸 수 있어야',one=[('좁은 틈에 걸렸고',.30),('통로를 넓혀 해결했습니다',.94),('완성된 모양만 남기면',.96),('그 경험을 가져갑니다',.99)],three=[('이전 기록과 경험이 남은 팀은',.27),('걸렸던 지점을 바로 시험할 수 있죠',.50),('실패를 반복하자는 뜻이 아닙니다',.65),('그때 얻은 교훈을',.94)],labels=[['좁은 틈에서 멈춘 캐릭터','통로를 넓혀 해결','실패와 해결을 함께 기록'],['새 통로에 이전 경험 적용','알고 있는 막힘부터 시험','배운 해결법으로 다시 통과']],beats=['팀을 잃으면 경험도 사라진다','왜 이 폭이 필요한지 남기는 경험','해고에 대한 생각과 개발자의 성장','실패 기록을 다음 시험에 적용','팀을 지키는 일은 배움을 지키는 일']),
'29':dict(end='핵심입니다',one=[('화면의 한 점이',.14),('어느 바닥을 보고 있는지',.28),('깊이 정보를 읽으면',.43),('위치를 되짚을 수 있습니다',.58),('점을 찾는 겁니다',.99)],three=[('카메라를 옮겨 보세요',.12),('화면의 점은 달라져도',.40),('같은 무늬가 남습니다',.68),('깊이로 공간을 찾는 것이',.96)],labels=[['화면의 한 점','그 점의 깊이 정보','표면 위치를 찾아 상자 안인지 검사'],['같은 바닥과 같은 자국','카메라 위치만 변경','재구성한 지점에 자국 유지']],beats=['카메라를 돌려도 미끄러지지 않는 자국','화면의 점과 깊이로 표면 위치 찾기','상자 안의 점에만 무늬를 입힌다','카메라가 달라도 같은 표면에 남는 무늬','실제 화면을 설명하는 일반 데칼 원리']),
'32':dict(end='필요한 균형이 다르니',one=[('몬스터를 때리는 예시입니다',.40),('공통 공격력을 낮추면',.55),('함께 줄어듭니다',.94),('바뀐 거죠',.99)],three=[('같은 공격에서',.40),('피해만 낮춰 보세요',.55),('피해 막대는 그대로입니다',.94)],labels=[['같은 공격 · 두 종류의 상대','공통 공격력 낮추기','두 대상 피해가 함께 감소'],['동일한 공격을 다시 시험','플레이어 피해만 낮추기','몬스터 피해는 그대로']],beats=['대인전 하향이 보스전까지 바꾼다면?','하나의 조절값이 양쪽에 주는 영향','대인전 전용 피해 조정 도입','같은 공격 · 플레이어에게만 조정','서로 다른 전투의 균형을 따로 맞춘다']),
'34':dict(end='도움이 생깁니다',one=[('같은 조각 수를',.08),('두 예시를 보세요',.20),('왼쪽은 효과가 뒤쪽에 몰리고',.38),('초반부터 더 커집니다',.55),('더 큰 도움을 받습니다',.99)],three=[('같은 수의 조각을 가진 상태를',.20),('비교해 보세요',.55),('최대 단계까지 기다리지 않아도',.92)],labels=[['같은 조각 수를 동시에 수집','뒤에 몰린 효과와 비교','초반부터 더 큰 공격·방어 도움'],['양쪽 모두 조각 두 개','공격·방어 도움 비교','최대 단계 전에도 보상']],beats=['첫 조각들이 도움이 적다면?','같은 수집량 · 도움을 받는 시점 비교','초반 가호 효과를 높인 실제 조정','적게 모은 상태에서 차이 확인','탐험하고 다시 도전할 이유를 일찍 준다']),
'35':dict(end='무조건 예측할 수 없는 것이 아니라',one=[('가까우면 짧게 베고',.44),('멀면 다가와 공격하도록 만들었습니다',.95),('캐릭터만 뒤로 물리자',.96),('같은 장면이 되지 않는 거죠',.99)],three=[('같은 거리에서',.08),('두 행동을 후보로 두고',.25),('선택만 달리해 보죠',.50),('다음 행동은 달라질 수 있습니다',.95)],labels=[['가까운 거리 · 짧은 공격','멀어진 거리 · 접근 공격','달라진 조건에 따른 선택'],['같은 거리 유지','가능한 행동 두 개','다른 선택도 가능']],beats=['재도전에서 다른 공격이 나온 이유','거리만 달리해 행동을 비교','거리·방향·상태와 선택 확률','같은 거리에서도 두 선택 비교','순서보다 거리와 준비 동작을 읽기']),
'36':dict(end='지도 위의 위치만이 아니라',one=[('각자의 세계에 있습니다',.10),('소환 사인을 남깁니다',.20),('그 사인을 보이게 합니다',.43),('보이는 사인을 선택해야',.55),('내 세계에 들어옵니다',.99)],three=[('표식이 보이고',.40),('선택되고',.55),('한 공간에 모입니다',.78),('다른 방향에서 적에게 접근할 수 있죠',.96)],labels=[['같은 장소 · 서로 다른 세계','사인을 남기고 보이게 하기','사인 선택 후 같은 세계로'],['사인 표시','선택해 불러들이기','함께 적에게 접근']],beats=['같은 장소의 친구가 안 보인다?','각자 세계 → 사인 → 표시 → 선택','비밀번호와 합류한 황금빛 동료','두 세계에서 한 공간으로','만남을 연결하는 소환 과정'])}

def norm(s):return re.sub('[^가-힣a-z0-9]','',s.lower())

def endpoint(words,phrase):
    parts=[norm(w['text']) for w in words];joined=''.join(parts);p=norm(phrase)
    assert joined.count(p)==1,(phrase,joined)
    stop=joined.index(p)+len(p);total=0
    for i,v in enumerate(parts):
        total+=len(v)
        if total==stop:
            assert words[i]['end']>words[i]['start'];return i
    raise ValueError('Phrase does not end on an actual whole ASR word: '+phrase)

def caption_ends(words):
    result=[];count=0
    for i,w in enumerate(words):
        count+=len(norm(w['text']))
        nxt=len(norm(words[i+1]['text'])) if i+1<len(words) else 0
        if i==len(words)-1 or count+nxt>22 or (count>=7 and re.search('[.!?。！？,]$',w['text'].strip())):
            result.append(i);count=0
    return result

def main(n):
    spec=SPECS[n];cfg=read(HERE.parent/f'reference-config-{n}.json');lp=LOCKROOT/f'lock-{n}.json';lock=read(lp)
    root=WORK/'voice'/n/sha(lp)[:12]
    reviews=[read(root/'voice-qa-source'/f'{n}-{i}.json') for i in range(4)]
    spelling_path=LOCKROOT/f'word-review-{n}.json'
    spelling=read(spelling_path) if spelling_path.exists() else {}
    actual_reviews=reviews
    reviews=apply_reviews(n,root,reviews,lock,spelling)
    for i,q in enumerate(reviews):
        assert q['sha256']==sha(root/'approved-voice'/f'{n}-{i}.wav')
        assert norm(q['recognized'])==norm(lock['narrationKo'][i]),(n,i,q['differences'])
    compact={'19':'우회로가 다음 발견으로','22':'내가 고르는 발견 순서','23':'변경 공유와 결과 확인','25':'실패에서 배운 경험','29':'깊이로 표면 위치 찾기','32':'전투별로 나눈 조절 장치','34':'초반 탐험에 돌아오는 도움','35':'공격을 고르는 조건','36':'두 세계를 잇는 소환'}
    cfg['lock']=str(lp);cfg['compactBodyTitle']='엘든 링 · '+compact[n]
    cfg['clauseEnds']=[caption_ends(q['timestamped']) for q in reviews];cfg['spellingReviews']=spelling
    cfg['verificationEnd']=[3,endpoint(reviews[3]['timestamped'],spec['end']),'end']
    cfg.pop('verificationStartAtTake',None)
    for shot,take,anchors in [(1,1,spec['one']),(3,3,spec['three'])]:
        start={'wordEdge':[1,0,'start'],'progress':0} if shot==1 else {'localSeconds':.03,'progress':0}
        rows=[start]+[{'wordEdge':[take,endpoint(reviews[take]['timestamped'],p),'end'],'progress':v} for p,v in anchors]+[{'end':True,'progress':1}]
        cfg['native'][str(shot)]=dict(anchors=rows,labels=spec['labels'][0 if shot==1 else 1],phaseAnchors=[0,2,len(rows)-2],pilotAnchors=[1,2,len(rows)-2],description='원리 비교 모형 · 실제 내부 구현이나 패치 수치 아님')
    for row,label in zip(cfg['beats'],spec['beats']):row['label']=label
    cfg['selectionReview']['savedNoteRevision']=dict(sourceReview=str(HERE/'source-review.json'),footageReview=str(HERE/'footage-review.json'),changedNarrationMatchesObservedLimits=True)
    cfg['additionalEvidence']=[str(HERE/x) for x in ['scene-and-script-plan.json','source-review.json','footage-review.json','build_configs_clarity_v2.py','reviewed_words.py']]
    if spelling:cfg['additionalEvidence'].append(str(spelling_path))
    if n=='19':
        cfg['gameplayPools']['0']['observedUntil']=48
        cfg['gameplayPools']['1']=read(HERE.parent/'reference-config-22.json')['gameplayPools']['0']
    if n=='23':
        source=dict(cfg['gameplayPools']['1'])
        cfg['gameplayPools']['0']={**source,'start':230,'observedUntil':252}
        cfg['gameplayPools']['1']={**source,'start':254,'observedUntil':277}
    if n=='29':cfg['gameplayPools']['0']['start']=20;cfg['gameplayPools']['0']['observedUntil']=59
    if n=='35':cfg['gameplayPools']['0']['observedUntil']=1128;cfg['gameplayPools']['1']['start']=1158;cfg['gameplayPools']['1']['observedUntil']=1173
    target=LOCKROOT/f'reference-config-{n}.json';assert not target.exists(),'Preserve already bound configuration; review a changed version explicitly.'
    save(target,cfg);print(target)

if __name__=='__main__':
    for n in sys.argv[1:]:main(n)
