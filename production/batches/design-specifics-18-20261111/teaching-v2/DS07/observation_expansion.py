"""One-shot addition of useful source-observation beats before narration lock."""
import copy
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

ADDITIONS = {
'DS07': [
('07', '화면에 멈춰 있어도 달리고 있다',
 '이번에는 기체의 화면 위치와 지나가는 배경을 따로 보세요. 기체는 화면 아래의 비슷한 자리에 있지만, 길과 기둥은 계속 뒤로 흘러갑니다. 카메라가 기체를 따라가기 때문에 화면 좌표만으로는 이동 거리를 읽기 어려운 거죠. 기체 옆을 지나가는 사물과 속도계를 함께 보면, 게임 공간의 이동과 카메라가 보여 주는 움직임을 구분할 수 있습니다.',
 'Watch the vehicle on screen and the scenery separately. The vehicle stays near the bottom while the road and posts stream past. The following camera makes screen position a poor measure of world travel. Passing landmarks and the speedometer help separate world movement from camera movement.',
 [('kirby',141,157)],
 '실제 두 번째 바퀴를 기본 속도로 본다. 화면 속 기체의 대략적 위치와 지나가는 도로 표지를 서로 다른 표식으로 따라간다. 정확한 미터 수나 눈동자 추적값은 표시하지 않는다.'),
('08', '몸과 바닥을 따로 따라가 본다',
 '피트가 복도를 빠져나오는 구간을 이번에는 조금 느리게 보겠습니다. 몸의 자세가 바뀌는 동안에도 바닥 무늬는 계속 뒤로 지나가죠. 발만 확대해서 보기보다, 몸과 바닥을 같은 화면에 두어야 실제로 얼마나 이동하는지 함께 느낄 수 있습니다. 빠른 이동을 읽기 쉽게 표현하려면 전진하는 거리와 몸이 움직이는 리듬을 같이 맞춰야 한다는 뜻입니다.',
 'Now watch Pit leave the corridor at a slower playback speed. The floor keeps moving past as his pose changes. Keep his body and the floor together to read the travel as well as the animation. Readable fast movement depends on coordinating world travel and the rhythm of the body.',
 [('kidIcarus',26,36.5)],
 '앞 장면에서 이미 본 같은 복도 이동을 자세와 바닥의 관계라는 새로운 질문으로 한 번만 느리게 재관찰한다. 원본 두 화면 비율 유지. 접지·속력 수치를 추정하지 않는다.'),
],
'DS08': [
('10', '접근과 이륙과 착지를 함께 본다',
 '이번에는 다른 돌다리를 건너는 움직임을, 가까이 다가갈 때부터 착지까지 이어서 보세요. 링크가 발판의 끝에 도착하고, 몸이 떠오르고, 다음 땅 위에 내려옵니다. 점프하는 순간만 잘라 보면 그 앞의 접근과 뒤의 결과를 놓치기 쉽죠. 이렇게 세 단계를 함께 보면, 앞으로 가려는 선택을 게임이 어느 동작까지 이어 주는지 이해할 수 있습니다.',
 'Watch another crossing from the approach all the way to landing. Link reaches the edge, leaves the ground, then lands on the next surface. Showing only takeoff would hide both the approach and the result. These three stages show how the game carries a forward movement choice through the crossing.',
 [('ocarina',260,265.2)],
 '새 돌다리 접근→이륙→착지를 먼저 기본 속도로 한 번 재생. 이후 같은 행동을 0.5배로 한 번 보며 세 상태를 실제 프레임에서 표시한다. 입력 trace는 만들지 않는다.'),
],
'DS10': [
('01', '내려오는 동안 해야 할 일',
 '왼쪽 퍼즐판을 하나만 따라가 봅시다. 내려오는 뿌요의 색을 보고, 같은 색이 이어질 자리를 고른 뒤 방향을 맞춰 내려놓습니다. 다음에 나올 색도 옆에 보이니, 지금의 배치와 다음 순서를 함께 생각할 수 있죠. 뿌요가 사라진 다음 위에 있던 뿌요가 내려오면서 판의 모양도 바뀝니다. 이 과정을 보면 게임의 시간이 빨라질 때 판단과 조작의 여유가 함께 줄어드는 이유를 이해하기 쉽습니다.',
 'Follow only the left puzzle board. Read the falling colors, choose a matching position, then rotate and place the pieces. The next-piece preview lets you plan the following placement too. After pieces disappear, the pieces above fall and change the board. This sequence shows why faster game time can leave less room for both decisions and inputs.',
 [('puyo',8.5,19.5)],
 '이미 본 판을 왼쪽 보드에 주목해 재관찰한다. 현재 뿌요→다음 뿌요→배치→연쇄 뒤 지형 변화를 실제 위치에 표시. 실제 빌드 비교·성능 측정으로 표시하지 않는다.'),
('07', '한 번의 대응을 끝까지 본다',
 '이번에는 도전자 전투에서 캐릭터가 무대 밖으로 밀려난 뒤 돌아오는 과정까지 보겠습니다. 상대가 돌아오는 동안 다른 캐릭터도 위치를 바꾸고, 다시 공격을 주고받습니다. 한 번의 공격을 결정하는 시점은 그 뒤의 접근과 회피, 다음 공격에도 연결되는 거죠. 그래서 공통 판단을 고칠 때는 한 장면에서 공격을 피했는지만 보는 것으로 충분하지 않습니다. 다시 만난 두 캐릭터가 다음 행동까지 자연스럽게 이어 가는지도 확인해야 합니다.',
 'Follow the challenger fight through a launch offstage and the return. The other fighter also changes position before they exchange attacks again. One attack decision connects to later approaches, evasions, and attacks. Changing shared logic therefore needs more than a check of one avoided hit. The next interaction must also continue coherently after the fighters meet again.',
 [('smash',78,107.5)],
 '복귀→다시 접촉→다음 공격까지 실제 전투를 끊지 않고 관찰. 현재 녹화가 출시 버전이나 패치 전후 비교라는 표시는 금지. 화면에서 보이는 위치와 사건만 지칭한다.'),
],
}

def main():
    for number in range(7,13):
        ds=f'DS{number:02}'; folder=BASE/ds
        narration=read(folder/'narration.json'); plan=read(folder/'teaching-plan.json'); review=read(folder/'source-order-review.json')
        if plan.get('observationExpansionVersion'):
            raise RuntimeError(f'{ds} already expanded; refusing a second application')
        original=copy.deepcopy(narration['scenes']); plans=copy.deepcopy(plan['scenes'])
        additions=ADDITIONS.get(ds,[])
        if ds=='DS08':
            s=next(s for s in original if s['id']=='01')
            s['lines'][0]=s['lines'][0].replace('공격을 맞았으니 떨어진 이유를 쉽게 알 수 있습니다.', '공격을 맞았으니 떨어진 이유를 쉽게 알 수 있습니다. 무대 끝을 표시한 뒤, 접촉하는 순간과 밀려난 방향을 이어서 따라가 보세요. 바깥으로 나갔다가 돌아오는 과정까지 보면 경계와 공격의 관계가 더 잘 보입니다.')
            s['en']=s['en'].replace('The cause is clear because the character was hit.', 'The cause is clear because the character was hit. Mark the ledge and follow the contact and launch direction. The return to the stage also helps reveal how attacks relate to the boundary.')
        if ds=='DS11':
            s=next(s for s in original if s['id']=='04')
            s['lines'][0]=s['lines'][0].replace('플릭은 이 달리기 요청을 스틱을 빠르게 미는 한 동작에 담는 선택입니다.', '제로의 상체가 낮아지고 뒤로 잔상이 이어지는 구간을 보세요. 같은 장면 안에서도 서서 쏘거나 점프하는 자세와 대시 자세를 구분할 수 있습니다. 플릭은 이런 빠른 이동의 요청을 스틱을 빠르게 미는 한 동작에 담는 선택입니다.')
            sentences=s['en'].rsplit('. ',1)
            s['en']=sentences[0]+'. Watch Zero lower his upper body and leave a trail. The same sequence also shows standing shots and jumps, which have different poses. A flick can request fast movement through one quick stick motion.'
            plans['04']['preferredPresentation']='gameplay'
            plans['04']['editorialSequence']=['Brief generic button/double-tap icons, clearly not a measured input overlay.', 'Play Zero 8–35.5 once at native speed; follow low dash pose, trail, standing shot and jump.', 'If detail needs a replay, replay only one dash with its explicit pose-reading purpose.']
            s=next(s for s in original if s['id']=='07')
            s['lines']=['키드 이카루스 업라이징에서는 플릭 입력을 대시와 회피에 사용합니다. 게임 안의 안내 시범을 보면, 피트가 적을 향해 서 있는 동안 보라색 탄이 다가옵니다. 피트는 탄이 가까워진 뒤 옆으로 몸을 옮기고, 탄은 원래 서 있던 쪽을 지나가죠. 이번에는 같은 순간을 느리게 보면서 탄의 위치와 피트의 위치를 함께 따라가 보세요. 기다리는 구간과 몸을 빼는 구간을 나누면, 공격을 읽은 다음 움직인다는 리듬이 드러납니다. 실제 스틱 값은 녹화에 없으니 손의 빠른 입력은 옆의 설명 모형으로 연결하겠습니다.']
            s['en']='Kid Icarus: Uprising uses flick input for dashing and dodging. In its built-in demonstration, a purple projectile approaches while Pit faces the enemy. Pit moves aside after it gets close, and the projectile passes his earlier position. Now follow both positions during a slow replay. Separating the wait from the movement reveals the rhythm of reading an attack before moving. The recording has no live stick values, so our model will explain the quick hand motion.'
            oldref=copy.deepcopy(plans['07']['sourceWindowRefs'][0]); oldref.update(source='pit',start=8.5,end=13.3,claimRelationship='matching-observable-action',role='Native demonstration once, then one labeled slow-detail replay separating wait and dodge')
            plans['07']['sourceWindowRefs']=[oldref]
            plans['07']['visualIntent']={'before':'적 앞에서 피트가 서 있고 보라색 탄이 접근','action':'탄이 가까워진 뒤 피트가 옆으로 이동','result':'탄과 피트의 위치가 갈라지고 이전 위치를 탄이 통과'}
            plans['07']['editorialSequence']=['Native 8.5–13.3 once.', 'One labeled 0.25x slow-detail replay, marking projectile and prior character position.', 'Compare approach / dodge / passage frames; controller timing remains a separate model.']
            plans['07']['sourceCorrection']='The built-in how-to demonstration visibly shows wait→projectile approach→dodge. It is game footage from independent capture, not a reference lecture. No measured input delay asserted.'
        if ds=='DS10':
            plans['08']['sourceWindowRefs']=[]
            plans['08']['preferredPresentation']='diagram'
            plans['08']['visualIntent']={'before':'같은 공통 AI에서 여러 전투·모드로 선이 연결','action':'도전자 난도 조정과 모험 모드 아주 쉬움을 서로 다른 업데이트 카드에 분리','result':'변경 범위와 재검증 대상이 각각 읽힘'}
        new_scenes=[]; new_plans={}; mapping={}; new_maps=[]
        registry=read(folder/'source-review.json')
        for scene in original:
            old_id=scene['id']; new_id=f'{len(new_scenes)+1:02}'; mapping[old_id]=new_id
            scene['id']=new_id; new_scenes.append(scene); new_plans[new_id]=plans[old_id]
            for after,title,ko,en,refs,purpose in additions:
                if after!=old_id: continue
                add_id=f'{len(new_scenes)+1:02}'
                new_scenes.append({'id':add_id,'title':title,'lines':[ko],'en':en})
                v=copy.deepcopy(plans[old_id]); v['title']=title; v['preferredPresentation']='gameplay';v.pop('diagramAsset',None)
                v['sourceWindowRefs']=[{'source':key,'start':a,'end':b,'role':'nativeFirst or specifically justified slow-detail revisit; no filler loops','claimRelationship':'matching-observable-action','evidenceStatus':'sampled-source-frames-reviewed; final edit QA pending','evidenceLimitation':registry[key]['currentAudit']['correctionsAndLimits']} for key,a,b in refs]
                v['visualIntent']={'before':title+'의 시작 상태를 같은 게임 화면에서 확인','action':purpose,'result':'앞 설명을 실제 동작의 원인·행동·결과와 연결'}
                v['diagramConcept']={'title':title,'objects':['실제 관찰 대상','이전 위치 또는 상태','결과 위치 또는 상태'],'change':purpose,'comparison':'수치나 입력을 추정하지 않고 화면에 보이는 변화를 비교'}
                v['editorialSequence']=[purpose]
                v['observationPurpose']=purpose;new_plans[add_id]=v
                new_maps.append({'referenceSeconds':[v['sourceSection']['start'],v['sourceSection']['end']],'sceneIds':[add_id],'retainedLearning':title,'addedExplanation':purpose,'visibleTeaching':'기존 원본 예시 바로 옆에 실제 동작 관찰을 보강. 새로운 장이나 성능 실측 주장으로 바꾸지 않는다.'})
        for item in review['sourceTeachingMap']:
            item['sceneIds']=[mapping[s] for s in item['sceneIds']]
        review['sourceTeachingMap']+=new_maps
        review['sourceTeachingMap'].sort(key=lambda x:min(int(s) for s in x['sceneIds']))
        for index,scene in enumerate(new_scenes):
            new_plans[scene['id']]['boundaryToNext']=new_scenes[index+1]['title'] if index+1<len(new_scenes) else '기존 엔딩'
        narration['scenes']=new_scenes;plan['scenes']=new_plans
        plan['observationExpansionVersion']='observed-action-beats-v1'
        plan['observationExpansionPolicy']='No character-count/duration target. Added only visible native action, purposeful detail and result next to the existing example; original claim order preserved.'
        plan['narrationLock']='pending prepare and caption validation'
        if ds=='DS10':
            plan['additionalSourceDecision']='Celeste 400–435 was inspected but mostly transitions/retries/standing. It does not improve the timing case clearly enough, so no unrelated platforming example was added.'
        save(folder/'narration.json',narration);save(folder/'teaching-plan.json',plan);save(folder/'source-order-review.json',review)
        print(ds,len(new_scenes),'scenes')

if __name__=='__main__':
    main()
