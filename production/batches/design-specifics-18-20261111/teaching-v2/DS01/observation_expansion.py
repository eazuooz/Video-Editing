"""Add purposeful narrated observations beside the existing reference steps.
No synthetic silence, unverified action or target-duration padding is added.
DS01 scenes01–08 are an immutable completed-voice boundary.
"""
import copy
import hashlib
import json
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text('utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf-8')

ADDITIONS={
'DS02':{
'04':('이번에는 바닥의 굴곡을 기준으로 보겠습니다. 내려가는 구간과 다시 올라가는 구간을 이어 보면, 소닉이 같은 방향으로 가도 지형을 통과하는 리듬이 달라집니다. 화면이 옆으로 따라가므로 캐릭터의 화면 위치만 보지 말고, 뒤로 지나가는 지면과 함께 빠르기를 읽어 보세요. 이 연결을 알아야 다음 비탈이나 고리에 도착할 때 얼마만큼 여유가 남는지 예상할 수 있습니다.',
'Now use the shape of the ground as a reference. Sonic keeps moving forward, but the rhythm changes across descents and rises. As the camera follows, judge speed against the passing terrain, not just his screen position. That relationship helps predict the time available before the next slope or loop.'),
'06':('매들린이 발판에 도착했다고 관찰을 끝내지 말고, 그 자리에서 다음 벽이나 발판으로 이어지는 움직임까지 보겠습니다. 먼저 착지할 곳을 찾고, 다음에는 발이 닿은 뒤 몸의 방향이 어떻게 달라지는지 따라가 보세요. 두 순간이 자연스럽게 연결되면 플레이어는 한 번의 점프 결과를 확인하면서 다음 행동도 준비할 수 있습니다. 녹화에 없는 버튼 입력을 추정하는 대신, 눈에 보이는 출발과 도착의 관계를 비교하는 것입니다.',
'Keep watching after Madeline lands, through her movement toward the next wall or platform. Find the landing place first, then follow how her direction changes after contact. A clear connection lets players confirm one jump while preparing the next action. We compare visible departure and arrival rather than infer button inputs absent from the recording.'),
'10':('한 번은 마리오의 몸만 따라가고, 이어서 같은 교환에서 쿠파의 몸만 따라가 보겠습니다. 두 인물이 화면에서 차지하는 크기뿐 아니라, 공격 자세를 취한 뒤 다시 자리를 바꾸는 흐름에 주목하세요. 큰 동작을 보여 주는 동안 상대가 어디로 움직였는지도 함께 보면, 캐릭터의 무게감이 왜 상대와의 거리 판단으로 이어지는지 이해하기 쉽습니다. 이 녹화는 내부 수치를 재는 대신, 서로 다른 동작을 플레이어가 어떻게 읽는지 보여 줍니다.',
'Follow Mario through one exchange, then follow Bowser through that same exchange. Watch the return from an attack pose to movement, as well as each fighter\'s size. Notice where the opponent moves during a large action to connect perceived weight with spacing. This recording shows readable actions rather than measured internal values.'),
'12':('셀레스트에서는 무너지는 다리 위를 이동하다 다음 가장자리로 넘어가는 흐름까지 이어서 보겠습니다. 이동할 바닥이 사라지는 상황이므로, 플레이어는 도착한 위치를 확인하고 곧바로 다음 공간을 찾아야 합니다. 소닉의 길게 이어지는 이동과 이 짧은 발판 이동을 비교하면, 손맛을 하나의 빠르기만으로 정할 수 없는 이유가 보입니다. 목표까지 얼마나 남았는지와 다음 동작이 어디서 시작되는지가 읽혀야 조작을 계속 이어 갈 수 있습니다.',
'In Celeste, watch movement across the collapsing bridge through the jump toward the next ledge. As the footing disappears, players must confirm their position and find the next safe space. Compare those short movements with Sonic\'s continuous travel to see why speed alone does not define control feel. Readable distance to the goal and the start of the next action help players keep acting.')},
'DS03':{
'07':('여기서는 벽 가까이 가는 순간과 몸이 발판에 머무는 순간을 따로 찾아보겠습니다. 처음에는 어느 공간으로 이동했는지만 보고, 이어서 그 공간에 닿기 전까지 남은 가로 간격을 확인하세요. 높이가 비슷해 보여도 가장자리를 지나쳤는지, 벽에 가까워졌는지에 따라 다음에 할 수 있는 행동이 달라집니다. 공중 조작을 설명할 때 착지 지점을 함께 남겨 두어야 하는 이유입니다.',
'Locate the approach to a wall and the moment Madeline reaches a platform. First follow the destination, then watch the horizontal gap before she reaches it. At similar heights, passing an edge or approaching a wall can lead to different next actions. This is why the landing place should remain visible when explaining air control.'),
'10':('먼저 아래쪽에서 싸우는 구간부터 위쪽 발판으로 이동하는 구간까지 끊지 않고 보겠습니다. 그다음에는 사무스의 높이와 공격이 향하는 곳을 번갈아 따라가 보세요. 화면 위로 올라가는 일은 단순히 더 높은 곳에 도착하는 데서 끝나지 않고, 머리를 향해 공격할 위치를 만드는 일로 이어집니다. 여기서는 드레드의 실제 동작으로 공격 위치를 읽고, 고전 작품의 점프 시간을 그대로 비교하지는 않습니다.',
'Watch continuously from the lower fight to the move onto the elevated platform. Then alternate attention between Samus\'s height and the direction of her fire. Reaching that height also creates a position from which she can attack the head. Dread demonstrates attack positioning here, not the original game\'s jump timing.'),
'18':('마지막 관찰에서는 한 점프의 정상보다 착지 다음의 움직임에 집중해 보세요. 마리오가 지면에 돌아온 뒤 계속 달리고 다시 장애물을 넘는 흐름을 보면, 공중과 지상의 규칙이 번갈아 이어집니다. 몸이 화면에서 사라지거나 다른 구간으로 잘리는 대신 이 연결을 끝까지 보면, 착지할 때 값을 정리해야 하는 이유가 눈에 들어옵니다. 점프 한 번을 다듬은 뒤에도 연속으로 움직일 때 같은 반응이 돌아오는지 확인해야 합니다.',
'For the final observation, focus on movement after landing rather than on the jump apex. Mario returns to the ground, keeps running and clears another obstacle as ground and air rules alternate. Watching that entire connection helps explain why state values need to reset on landing. After tuning one jump, check that the response remains consistent during continuous movement.')},
'DS04':{
'08':('발이 바닥에 붙어 있는 모습과 높이 떠 있는 모습을 한 번씩 확인한 뒤, 공격이 닿는 순간에도 같은 기준을 유지해 보겠습니다. 바닥이 어디인지 알고 보면 몸이 위아래로 바뀐 것인지, 실제로 공중에 있는 것인지 구분하기 쉽습니다. 전체 동작을 본 다음 접촉 부근만 느리게 보면, 자세의 변화와 바닥과의 거리를 함께 읽을 수 있습니다.',
'Identify grounded and airborne poses, then retain that reference when an attack makes contact. Knowing the floor position helps distinguish a vertical pose change from being airborne. After the full action, a slower contact replay lets us read the pose and its distance from the floor together.'),
'16':('칼이 보이는 구간에서는 손잡이보다 칼끝이 그리는 큰 곡선을 먼저 따라가 보세요. 칼이 몸 앞을 가로지른 뒤 사냥꾼이 다음 자세로 옮겨 가는 것까지 연결하면, 접촉한 한 장만 볼 때 놓친 진행 방향이 드러납니다. 느린 재생에서는 그 궤적을 알아보는 데 집중하고, 게임이 실제로 공격자와 피격자의 시간을 따로 처리했는지는 자체 모형의 조건과 구분하겠습니다.',
'Where the blade is visible, follow the broad arc of its tip before watching the grip. Continue through the hunter\'s next pose to see the direction that a single contact frame hides. Slow playback reveals that path, while separate attacker and defender timing remains a condition of our own model.'),
'19':('여러 적이 있는 교환에서는 한 명의 반응을 읽은 다음 시선을 다음 상대에게 옮겨야 합니다. 이번에는 먼저 공격받은 적이 밀려나는 쪽을 보고, 그 뒤 공격자가 어디에 서서 다음 타격을 시작하는지 찾아보세요. 각각의 반응이 강하게 보이는 것과 연속 전투를 놓치지 않는 것이 함께 필요하다는 점을 실제 흐름에서 확인할 수 있습니다.',
'In a group exchange, attention moves from one target\'s reaction to the next opponent. Follow the struck enemy\'s movement, then locate the attacker when the next strike begins. The continuous fight needs both a clear individual reaction and a readable sequence of actions.')},
'DS05':{
'03':('뛰기 전 바닥에 있던 위치를 기준으로 남겨 두고, 몸이 가장 높이 올라간 때와 다시 닿은 때를 차례로 보세요. 배경을 함께 보면 화면 속 마리오의 이동과 카메라가 따라온 이동을 혼동하지 않고 높이 변화를 읽기 쉽습니다.',
'Keep the original ground level in mind while watching the highest point and the landing. The background helps distinguish Mario\'s screen movement from the camera\'s following motion.'),
'09':('이번에는 코너 진입부터 빠져나온 뒤까지 한 호흡으로 보겠습니다. 기체가 기울어지는 순간에 관찰을 끊지 않고 자세가 돌아오는 데까지 보면, 방향을 꺾은 결과가 다음 직선 주행으로 이어집니다. 그동안 코스의 벽과 기체 사이의 간격도 함께 남겨 두어야 움직임을 판단할 기준이 생깁니다.',
'Watch through the corner entry, exit and return to straight travel. Continuing until the machine settles connects the turn to the next stretch of movement. Keep the course walls and the gap around the machine visible as references.'),
'11':('이 장면은 다음 발판이 보이는 상태에서 접근하고, 넘어간 뒤 다시 진행하는 구간까지 이어서 보겠습니다. 레이맨의 몸을 화면 가운데로 상상해 옮겨 보면 앞쪽 여백이 얼마나 줄어드는지 비교할 수 있습니다. 앞으로 보이는 거리는 장식이 아니라 다음 조작을 준비할 여유가 됩니다.',
'Watch the approach to the visible platform, the crossing and the movement afterward. Imagine moving Rayman to the screen center to compare how much forward space would be lost. That visible distance gives time to prepare the next action.')},
'DS06':{
'06':('이번에는 로딩 표시에서 멈추지 않고, 목표 안내가 나온 뒤 첫 이동으로 넘어가는 데까지 보겠습니다. 기다리는 동안 목표를 읽고, 화면이 바뀌면 캐릭터가 갈 길을 확인하게 됩니다. 이런 순서를 알아야 안내를 지우지 않고도 다음 행동으로 더 자연스럽게 이어 줄 지점을 찾을 수 있습니다.',
'Continue beyond the loading indicator through the goal display and into the first movement. Players read the goal while waiting, then locate their route when the scene changes. This sequence helps identify a smoother handoff without discarding useful instructions.'),
'09':('유령 강아지가 차 쪽으로 이끄는 부분부터 보면, 장비가 갑자기 생기는 대신 찾아가는 과정이 앞에 놓여 있습니다. 루이지가 장비를 꺼내고 빛을 보여 주는 동안에는 무엇을 얻었는지와 어떤 기능이 있는지가 함께 전달됩니다. 이어서 화면의 조작 안내가 돌아오는 순간까지 봐야, 연출에서 배운 정보가 다음 행동으로 넘어가는 지점을 놓치지 않습니다.',
'Starting with Polterpup leading Luigi to the vehicle shows how the equipment is found. Taking it out and demonstrating its light communicate both the new object and its function. Continue until the control prompt returns to locate the handoff from the presentation to the next action.'),
'13':('이제 복도 이동과 문 전환, 다음 방의 첫 모습을 하나의 흐름으로 다시 보겠습니다. 걷는 동안은 갈 곳을 고르고, 문이 열릴 때는 다음 공간을 기다리고, 방이 보이면 다시 주변을 살피게 됩니다. 단지 검은 화면의 초 수를 재기보다, 이 세 구간에서 새로 알게 되는 것과 할 수 있는 것을 나누어 보세요. 같은 길이의 영상 안에서도 시간이 맡은 역할이 달라진다는 점을 읽을 수 있습니다.',
'Now watch the corridor, door transition and first view of the next room as one sequence. Walking offers a route choice, the door creates anticipation, and the new room invites exploration. Compare what becomes known or possible in each part rather than only timing the black screen. Different parts of the same sequence serve different purposes.')}
}

NEW01={
'id':'13b','title':'다음 교환으로 돌아갈 때와 승부가 끝날 때',
'lines':['마지막으로 짧은 타격 교환과 경기 종료를 나란히 떠올려 보겠습니다. 스트리트 파이터에서는 접촉 뒤 두 사람이 다시 간격을 바꾸며 다음 공격으로 이어집니다. 이번에는 빛나는 효과보다 접촉 직전의 거리와 반응이 끝난 뒤 위치를 보세요. 이어지는 스매시에서는 상대가 무대 밖으로 밀려난 뒤 종료 표시가 나타나므로, 결과를 읽는 시간을 경기 흐름의 마침표로 씁니다. 앞의 장면은 다음 선택으로 돌아가야 하고, 뒤의 장면은 승부가 끝났다는 사실을 받아들여야 하니 강조할 시간의 역할도 다릅니다. 이렇게 보여 줄 사건을 먼저 정하고 그 사건이 읽힌 뒤 원래 흐름으로 돌려놓으면 짧은 정지도 목적이 분명해집니다.'],
'en':'Finally, compare a short exchange of attacks with the end of a match. In Street Fighter, contact leads into new spacing and the next attack. Watch the distance before contact and the positions after the reaction, rather than just the bright effect. In Smash, the opponent leaves the stage and the finish display closes the sequence. One scene returns to the next choice, while the other lets the result of the match settle. Decide what event needs to be read, then return to the flow once that information is clear.'}

WINDOWS={
'DS02':{'01':[('sonic',5.2,16),('celeste',0,17.8)],'04':[('sonic',5.2,41.8)],'06':[('celeste',79.5,103)],'12':[('sonic',5.2,16),('celeste',52,65.3)]},
'DS03':{'07':[('celeste',79.5,103)],'10':[('metroid',10.5,42)],'18':[('mario',6.5,43)]},
'DS04':{'16':[('iceborne',.2,6.6),('iceborne',23.2,34.8)],'19':[('armsHelix',19.6,29.6),('finalFight',77.3,96)]},
'DS05':{'09':[('kirby',124,155)],'11':[('rayman',60.5,81.5)]},
'DS06':{'06':[('sonic',.5,33)],'09':[('luigi',.2,42.8)],'13':[('residentEvil',52,87.5)]},
}

def main():
    for ep in ['DS01','DS02','DS03','DS04','DS05','DS06']:
        lock=load(BASE/ep/'teaching-plan.json').get('narrationLock')
        if isinstance(lock,dict) and lock.get('status','').startswith('locked-'):
            raise SystemExit(f'{ep} narration is locked; this historical authoring script must not modify live TTS inputs.')
    report={'intent':'Purposeful, narrated actual-game observation beside the retained original teaching steps.','measuredDurationShare':None,'needsAudioDurationMeasurement':True,'episodes':{}}
    for ep in ['DS01','DS02','DS03','DS04','DS05','DS06']:
        folder=BASE/ep;n=load(folder/'narration.json');p=load(folder/'teaching-plan.json');mapping=load(folder/'source-order-review.json')
        locked=copy.deepcopy(n['scenes'][:8]) if ep=='DS01' else None
        before=sum(len(' '.join(s['lines'])) for s in n['scenes']);changed=[]
        for sid,(ko,en) in ADDITIONS.get(ep,{}).items():
            scene=next(s for s in n['scenes'] if s['id']==sid)
            if ko not in scene['lines']:
                scene['lines'].append(ko);scene['en']+=' '+en
            changed.append(sid)
            v=p['scenes'][sid];v['observationExpansion']={'purpose':'Whole action, named observation focus, visible outcome; continuous narration.','ko':ko,'nativeFirst':True,'silentPadding':False,'loopToHitRatio':False}
            for m in mapping['sourceMapping']:
                if sid in m.get('newSceneIds',m.get('sceneIds',[])):m.setdefault('addedObservation',{})[sid]=ko
        if ep=='DS01':
            if not any(s['id']=='13b' for s in n['scenes']):n['scenes'].insert(next(i for i,s in enumerate(n['scenes']) if s['id']=='14'),NEW01)
            v=copy.deepcopy(p['scenes']['13']);v.update(preferredPresentation='gameplay',summary=False,
                visualIntent={'before':'평범한 교환과 경기 종료의 서로 다른 결과','action':'거리→접촉→반응 뒤 위치→다음 선택 또는 종료를 관찰','result':'강조한 뒤 어느 흐름으로 돌아가는지 구별'},
                sourceWindowRefs=[{'source':'sf6','start':8,'end':21,'role':'matched','teachingRole':'contact followed by spacing and renewed combat','evidenceStatus':'verified-independent-gameplay'},
                                  {'source':'smash','start':330,'end':346.3,'role':'matched','teachingRole':'launch and match finish in one observed sequence','evidenceStatus':'verified-independent-gameplay'}])
            v.pop('diagramAsset',None);v.pop('diagramPlayback',None);v['sourceRange']='기존 결론 직전 관찰 보충';v['observationExpansion']={'nativeFirst':True,'silentPadding':False,'loopToHitRatio':False,'purpose':'Contrast the visible continuation of normal combat with a match-ending result.'}
            p['scenes']['13b']=v
            if not any('13b' in m.get('sceneIds',m.get('newSceneIds',[])) for m in mapping['sourceMapping']):
                mapping['sourceMapping'].append({'referenceRange':'기존 최종 효과 비교 뒤 관찰 보충','sceneIds':['13b'],'retainedTeachingLogic':'정지와 강조를 사건의 중요도와 다음 흐름에 맞춘다','addedObservation':'SF6의 접촉 뒤 교환 복귀와 Smash의 종료까지, 별도로 검증한 실제 영상으로 결과 비교','doesNotReorderOriginalSteps':True})
            assert locked==n['scenes'][:8],'Completed DS01 voice scenes must not change'
            changed=['13b']
        for sid,windows in WINDOWS.get(ep,{}).items():
            v=p['scenes'][sid];old=v['sourceWindowRefs'];new=[]
            for source,start,end in windows:
                r=copy.deepcopy(next((r for r in old if r['source']==source),{'source':source,'role':'context'}));r.update(start=start,end=end,evidenceStatus='verified-source-audit-expanded-continuous-window');new.append(r)
            v['sourceWindowRefs']=new
        if ep=='DS03':
            sr=load(folder/'source-review.json');other=load(BASE/'DS02'/'source-review.json')
            assert sr['celeste']['sha256']==other['celeste']['sha256']
            win=[79.5,103,'Continuous room traversal, wall proximity, horizontal gaps and landing. Same verified file as DS02 source audit.']
            if win not in sr['celeste']['verifiedWindows']:sr['celeste']['verifiedWindows'].append(win)
            write(folder/'source-review.json',sr)
        after=sum(len(' '.join(s['lines'])) for s in n['scenes'])
        p['observationExpansion']={'changedSceneIds':changed,'policy':'Preserve original teaching order; no invented input telemetry or effect measurements.','targetPresentation':'Existing baseline actual60/explanation40, confirmed after TTS with actual durations.','durationRatioStatus':'pending-realized-audio-and-cut-duration','addedKoreanCharacters':after-before}
        p['narrationLock']='pending prepare and caption validation'
        write(folder/'narration.json',n);write(folder/'teaching-plan.json',p);write(folder/'source-order-review.json',mapping)
        report['episodes'][ep]={'changedSceneIds':changed,'beforeChars':before,'afterChars':after,'addedChars':after-before,'first8Preserved':locked==n['scenes'][:8] if locked else None}
    write(BASE/'DS01'/'observation-expansion-receipt.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
