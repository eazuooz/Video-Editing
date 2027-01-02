"""Chapter entries shared by the local player and both description drafts."""
import json
import re,sys
from pathlib import Path

P = Path(__file__).resolve().parent
sections = [
    ('goal','그림 한 장으로 무엇을 만들까?', 'From a drawing to a playable character'),
    ('tools','이미지 도구와 Claude Code', 'What to ask each AI tool'),
    ('07','GitHub에서 요청문 19개 찾기', 'Find the 19 prompts on GitHub'),
    ('whyfront','옆모습이 필요한 이유', 'Why the side view matters'),
    ('11','헬멧 단면을 3D로 연결하기', 'Turn helmet measurements into a mesh'),
    ('13','장갑 안쪽의 틈 고치기', 'Fix the space between the fingers'),
    ('16','갑옷의 빛과 그늘 나누기', 'Cel shading on the armor'),
    ('19','관절을 심고 동작 옮기기', 'Rig the model and transfer motion'),
    ('21','발이 밀릴 때 무릎 맞추기', 'Stop foot sliding with inverse kinematics'),
    ('23','꿀이 솟는 모양을 저장하는 법', 'Animate the splash with a vertex animation texture'),
    ('29','컴퓨터에서 연습 모드 열기', 'Run practice mode locally'),
    ('base','3번 기술의 지연 시간 바꾸기', 'Find Burst and change its delay'),
    ('02','0초와 0.32초 비교하기', 'Compare the two attacks at quarter speed'),
    ('logic','내 공격에 타이밍 적용하기', 'Match an effect to a different attack'),
    ('37','마지막 세 가지 확인', 'Three checks for your character'),
]

model_sections = [
    ('rings','고리를 이어 삼각형 메시 만들기','From a ring of points to a mesh'),
    ('four','네 방향에서 원화와 겹쳐 보기','Check the model against the drawings'),
    ('jaw','얼굴 윤곽과 미소의 비율','Build a face and measure the smile'),
    ('locks','헬멧 속 앞머리 여섯 가닥','Fit the bangs under the helmet'),
    ('shell','팔에 맞춰 옷 입히기','Fit the sleeve to the arm'),
    ('fit','소매를 뚫는 정점 761개 고치기','Fix 761 intersecting sleeve vertices'),
    ('front','뒷모습에서 찾은 꼬리 문제','Attach the tail without a support'),
]

def chapters(rows):
    indices = {row['key']:row['i'] for row in rows}
    items=sections
    if 'rings' in indices:
        items=[('palm','장갑 조립과 엄지 옆 빈틈','Build the glove and check the thumb gap') if k=='13' else (k,a,b) for k,a,b in sections]+model_sections
    return sorted((indices[key],ko,en) for key,ko,en in items)

if __name__=='__main__':
    edition='model-v3' if 'model' in sys.argv else 'lesson-v2'
    data=json.loads((P/'local'/edition/'edit/timing.json').read_text(encoding='utf8'))
    rows=data['rows']
    for lang,idx in [('ko',1),('en',2)]:
        lines=[]; last=-10
        for entry in chapters(rows):
            t=rows[entry[0]-1]['first']//60
            assert t-last>=10 and data['frames']/60-t>=10
            last=t
            lines.append(f'{t//60:02}:{t%60:02} {entry[idx]}')
        path=P/f'description.{lang}.txt'
        new,n=re.subn(r'(?m)^00:00 [^\n]+(?:\n\d+:\d\d [^\n]+)+','\n'.join(lines),path.read_text(encoding='utf8'))
        assert n==1
        path.write_text(new,encoding='utf8')
        if lang=='ko': print('\n'.join(lines))
