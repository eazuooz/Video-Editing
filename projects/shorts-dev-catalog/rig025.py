"""025 preflight of the actual FBX names and dialogue assignments before loading Unity."""
from decisions import P, R, read, sha, store, check, inventory
from stance025 import verify
from pathlib import Path
import re


def embedded_names(blob, kind):
    return [s.decode('ascii') for s in re.findall(rb'([\x20-\x7e]{2,96})\x00\x01'+kind.encode('ascii'), blob)]


def inspect():
    contact = P/'trials/025-contact-model.json'
    stance = P/'trials/025-stance.json'
    assert verify() == read(stance)
    inputs = P/'trials/025-input.json'
    pins = read(inputs)
    plan = P/'plans/025.json'
    if sha(plan) != pins['planSha']:
        plan = P/'drafts/025-preflight.json'
    assert sha(plan) == pins['planSha']
    script = read(plan)
    assert check(25,script,inventory()) == pins['experiments']
    shots = {k for row in pins['referenceShots'] for k in row.split('·')}
    assert shots == {line['shot'] for line in script['lines']}
    assert all(row.split('　')[1] == shot for row,shot in zip(
        script['refmap']['A14'], pins['referenceShots'], strict=True))
    data = {}
    for key, item in read(contact)['assets'].items():
        f = R/item['path']
        meta = Path(str(f)+'.meta')
        assert sha(f) == item['sha256'] and sha(meta) == item['meta']
        blob = f.read_bytes()
        assert blob.startswith(b'Kaydara FBX Binary')
        kind = re.search(r'(?m)^ +animationType: (\d+)', meta.read_text('utf8'))
        data[key] = dict(models=embedded_names(blob,'Model'), materials=embedded_names(blob,'Material'),
                         animation=embedded_names(blob,'AnimStack'), animationType=int(kind.group(1)))
    actor, walk, chair = [data[k] for k in ('011/Character_3_1_1.fbx','011/Walk_A.fbx','001/Chair_1_A.fbx')]
    assert actor['models'][0] == 'Character_3_1_1' and actor['models'][1:] == walk['models']
    assert walk['animation'] == ['Walk_A'] and chair['models'] == ['Chair_1_A']
    assert actor['animationType'] == walk['animationType'] == 1
    for stem in ('Hand','Leg','UpperLeg','Foot','Toes'):
        assert all(walk['models'].count(stem+'.'+side)==1 for side in 'LR')
    # Two radius-3 cm markers meet at 6 cm separation. Verify the boundary, not only the 8 cm miss.
    overlap = [distance <= 3+3 for distance in [0,5.99,6,6.01,8]]
    assert overlap == [True,True,True,False,False]
    return dict(n=25, plan=sha(plan), input=sha(inputs), test=sha(Path(__file__)),
                references=pins['referenceShots'], assets=data, model=sha(contact), stance=sha(stance),
                handDistanceCm=[0,5.99,6,6.01,8], contact=overlap,
                next=['Unity에서 Walk_A를 실제 인물에 샘플링한다. 뼈 이름이 같아도 클립 경로와 바인딩은 별도로 확인한다.',
                      '손바닥 중심이 실제로 만나는지 확인한 뒤 양손에 붙인 두 표식과 한쪽만 고정한 표식을 별도로 비교한다.',
                      '앉은 모습은 골반 관절과 의자 사이가 아닌 접촉면 두 곳의 간격으로 확인한다. 앞코와 뒤축의 바닥 접촉도 따로 본다.'],
                limitations='FBX에 저장된 이름과 모형 계산만 확인했다. 실제 동작은 Unity 시험 촬영으로 확인한다.',
                pilot=False, locked=False, humanApproved=False)


if __name__ == '__main__':
    record = inspect()
    f = P/'trials/025-rig.json'
    if not f.exists():
        store(f, record)
    assert read(f) == record
    print('025', len(record['assets']['011/Walk_A.fbx']['models']), 'shared names', sha(f))
