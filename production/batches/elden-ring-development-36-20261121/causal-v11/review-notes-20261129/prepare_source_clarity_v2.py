"""Versioned clarity repair; retain successful voice takes byte for byte."""
from pathlib import Path
import json,hashlib,copy
N=Path(__file__).resolve().parent
R=N/'source-clarity-v2';W=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,q):
    text=json.dumps(q,ensure_ascii=False,indent=2)+'\n';p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():assert p.read_text('utf8')==text
    else:p.write_text(text,'utf8')
CHANGES={
'23':{2:("이 게임을 만들 때, 멀리 떨어진 개발자들은 어떻게 소통했을까요? 개발진은 이미 쓰던 이메일과 전화, 화상 대화를 회사 전체로 확대하고 필요한 기반을 마련했다고 설명했습니다. 연락할 수 있는 방법을 팀 전체에 갖춘 겁니다.","How did the developers communicate while working apart? They described extending existing email, phone and video communication across the company and establishing the needed infrastructure.")},
'25':{3:("같은 좁은 통로를 다시 만들 때, 이전 기록과 경험이 남은 팀은 걸렸던 지점을 바로 시험할 수 있죠. 실패를 반복하자는 뜻이 아닙니다. 그때 얻은 교훈을 다음 시도에 쓸 수 있어야 한다는 겁니다. 팀을 지킨다는 말에는 그 배움도 지킨다는 의미가 있습니다.","When building another narrow passage, a team that retains its records and experience can test the known snag immediately. The point is to apply the lesson in the next attempt, not repeat failure. Keeping the team also preserves what it learned.")},
'29':{
2:("깊이만으로는 자국의 모양이 나오지 않습니다. 찾아낸 점이 자국을 찍을 상자 안에 있는지도 검사합니다. 안쪽이면 그 위치에 맞는 그림 색을 읽습니다. 바깥쪽 점에는 무늬를 그리지 않습니다. 화면 전체가 아닌 원하는 표면에만 무늬가 나타나죠.","Depth alone does not define the mark. Check whether the reconstructed point lies inside the decal box. Inside it, sample the corresponding image color. Outside it, draw no pattern. The mark appears only on the intended surface."),
3:("이제 카메라를 옮겨 보세요. 화면의 점은 달라져도 다시 찾은 바닥 위치에는 같은 무늬가 남습니다. 화면 위치에서 시작해 깊이로 공간을 찾는 것이 핵심입니다. 엘든 링의 자국을 관찰하며 이해한 일반 원리이지, 이 장면의 내부 구현을 확인했다는 뜻은 아닙니다.","Now move the camera. The screen point changes, but reconstructing the same surface position keeps the pattern in place. This explains a general depth-based decal method through the observed marks, without claiming verified knowledge of this scene's internal shader.")},
'34':{
2:("그림자 나무의 가호는 실제 업데이트로 조정됐습니다. 전체 강화 단계 중 앞쪽 절반의 공격과 방어 효과가 더 높아졌습니다. 후반 상승은 더 완만하게 하고 마지막 단계도 조금 높였죠. 확장팩의 균형을 조정한 변경입니다.","A real update adjusted Scadutree Blessing. Attack and defense benefits increased in the first half of the enhancement levels. The latter half progresses more gradually, with a slight increase at the final level. This was a balance adjustment for the expansion."),
3:("이번에는 두 캐릭터가 같은 수의 조각을 가진 상태를 비교해 보세요. 초반 효과가 큰 쪽은 최대 단계까지 기다리지 않아도 도움이 생깁니다. 잠시 다른 길을 탐험하고 조각을 찾은 뒤 다시 도전해 보죠. 탐험에 따른 보상을 더 일찍 받는 겁니다.","Compare two characters with the same number of fragments. Stronger early effects help before the maximum level. Explore another route, find fragments, then try the challenge again: exploration provides its benefit sooner.")},
'35':{1:("먼저 시연 속 적에게 두 행동을 정해 줬습니다. 가까우면 짧게 베고, 멀면 다가와 공격하도록 만들었습니다. 같은 적 앞에서 캐릭터만 뒤로 물리자 선택한 행동이 바뀝니다. 순서를 외워도 내가 선 위치가 달라지면 같은 장면이 되지 않는 거죠.","Give the model enemy two actions: a short strike nearby, or an approaching attack from farther away. Move only the player backward and the selected action changes. Memorizing an order does not recreate the same situation when your position changes.")},
'36':{
1:("시연에서 두 캐릭터가 같은 모양의 장소에 서 있어도 각자의 세계에 있습니다. 도와줄 쪽이 바닥에 소환 사인을 남깁니다. 초대할 쪽은 아이템으로 그 사인을 보이게 합니다. 보이는 사인을 선택해야 친구가 내 세계에 들어옵니다.","The model characters stand at matching locations in separate worlds. The helper leaves a summon sign. The host uses an item to reveal it, then selects the visible sign to bring the friend into that world."),
2:("하지만 지도에서 같은 지점을 찾아도 바로 만나지는 못합니다. 친구끼리 비밀번호를 맞추면 서로의 사인을 찾는 데 도움이 됩니다. 실제 전투 장면의 황금빛 동료는 이렇게 합류한 뒤 함께 움직이는 상태입니다.","Reaching the same point on the map does not immediately connect the players. Matching multiplayer passwords helps friends find each other's signs. The golden companion in the real battle footage has already joined and is moving alongside the host."),
3:("두 세계를 이어 보세요. 표식이 보이고, 선택되고, 캐릭터가 한 공간에 모입니다. 이제 서로 다른 방향에서 적에게 접근할 수 있죠. 만나야 하는 것은 지도 위의 위치만이 아니라, 상대의 세계로 들어오는 소환 과정이었던 겁니다.","Connect the two worlds. The marker becomes visible, is selected, and the characters gather in one space. They can approach the enemy from different directions. Meeting requires the summoning process that connects worlds as well as the matching map location.")}}
def main():
    decisions=[]
    for n,changes in CHANGES.items():
        old=N/f'lock-{n}.json';q=read(old);root=W/'voice'/n/sha(old)[:12]
        q=copy.deepcopy(q);q['version']='causal-v11-saved-notes-source-clarity-v2';q['reuseUnchangedVoice']=[]
        for i in range(4):
            if i in changes:q['narrationKo'][i],q['narrationEn'][i]=changes[i]
            else:
                wav=root/'approved-voice'/f'{n}-{i}.wav'
                q['reuseUnchangedVoice'].append(dict(take=i,lock=str(old),lockSha256=sha(old),wav=str(wav),sha256=sha(wav)))
        q['inputs']+=[dict(path=str(old),sha256=sha(old)),dict(path=str(Path(__file__)),sha256=sha(Path(__file__)))]
        q['sourceClarityRepair']=dict(priorLock=str(old),changedTakes=list(changes),reason='Unresolved source-ASR ambiguities; simplify the affected wording without treating ASR alone as proof of a TTS defect. Same approved speaker/model, preserved source meaning and all unchanged PCM.',previousAudioPreserved=True)
        save(R/f'lock-{n}.json',q)
        decisions.append(dict(episode=n,changedTakes=list(changes),reuseTakes=[i for i in range(4) if i not in changes],lock=str(R/f'lock-{n}.json'),sha256=sha(R/f'lock-{n}.json')))
    save(R/'repair-plan.json',dict(episodes=decisions,newTakes=sum(len(x) for x in CHANGES.values()),scriptMeaningPreserved=True,humanListening=False,finalAcceptance=False))
    print(json.dumps(decisions,ensure_ascii=False))
if __name__=='__main__':main()
