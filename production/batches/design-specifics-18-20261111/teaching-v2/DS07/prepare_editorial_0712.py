"""DS07--12 CPU editorial evidence. Does not render, create speech, or pass delivery."""
import copy
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[3]
EPISODES = [f'DS{i:02d}' for i in range(7, 13)]

def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

# Agent observations of the contact boards, not assertions of continuous playback.
OBS = {
 'DS07': [
  ('START 후 가속, 다리·풀길 굽이·바위 터널을 지나 다음 구간으로 나온다.', '기체가 화면 아래에 머물고 주변 지형이 흘러간다. 하단 수치는 mph다.', '동일 속력의 통제 실험 또는 실제 미터 측정으로 사용하지 않는다.'),
  ('2번째 바퀴에서 다리, 복사 능력의 모습 변화, 풀길 굽이와 터널이 이어진다.', '추종 카메라와 지형의 흐름을 함께 볼 수 있다.', '복사 능력과 전투가 섞이므로 동일 기체·동일 속력 비교로 설명하지 않는다.'),
  ('피트가 복도를 돌아 녹색 회복 아이템을 지나며 전진하고 햇빛이 드는 출구에 닿는다.', '31~35초 전후에는 몸 전체와 바닥 무늬의 이동을 함께 볼 수 있다.', '컨트롤러 입력, 실세계 보폭, 발 접지 수치를 측정한 영상이 아니다.'),
  ('회전·사격 후 전진하다가 87~88초 이후 피격 효과와 붉은 화면이 나온다.', '이동에서 전투로 이어지는 맥락은 보인다.', '깨끗한 보행 주기 예시로 부적합. 피격 동작을 보행 과장으로 오인하게 하지 않는다.'),
  ('왼쪽 바닥·벽에서 뛰어 올라 파란 대각 대시로 선반에 닿고, 다시 우측 벽과 열매 쪽으로 이동한다.', '92.5~96.9초 첫 대시, 96.9~99.2초 다음 공중 이동을 독립된 행동으로 읽을 수 있다.', '게임 내부 속도나 입력 시각은 측정하지 않았다.')],
 'DS08': [
  ('마리오와 쿠파가 무대 위에서 싸우다 가장자리 바깥으로 밀려나고 매달리기·복귀를 한다.', '226초 전후 마리오, 229~232초 전후 쿠파의 가장자리 행동이 보인다.', '폭스·캡틴 팔콘·메타 나이트·요시의 고유 경계 규칙을 증명하는 자료가 아니다.'),
  ('쿠파의 가장자리 복귀와 이어지는 발사·공중 복귀·접촉이 진행된다.', '밖으로 나감과 다시 무대에 닿는 결과가 보인다.', '공격 이동 방지의 내부 판정이나 실제 입력은 보이지 않는다.'),
  ('셀레스트의 왼쪽 발판에서 위로 대시·등반한 뒤 내려와 우측 바닥 끝으로 이동하고 아래로 떨어진다.', '발판 밖 이동과 낙하의 위험 맥락을 보여 준다.', '자동 보호가 언제 꺼지는지에 대한 내부 규칙의 증거로 쓰지 않는다.'),
  ('링크가 물가의 섬으로 건너가지만 첫 구간에 물보라·가장자리 접촉이 있다.', '전체 이동 경로는 보인다.', '깨끗한 자동 점프 첫 예시로 쓰지 않는다. 93~97.8초로 교체한다.'),
  ('징검돌에 접근하여 도약·착지를 연달아 하고 파란 루피를 얻어 건너편 둑으로 간다.', '접근, 이륙, 착지와 다음 이동이 구별된다.', '물리적 버튼 기록은 없으므로 자동 점프 조작 설명은 별도 검증된 게임 규칙에 근거한다.'),
  ('표지판 근처에서 섬으로 간 뒤 가장자리 접근, 작은 돌 도약·착지, 둑 도착까지 이어진다.', '260~265.2초 전체 흐름과 263~264.7초의 짧은 핵심 구간을 구분할 수 있다.', '첫 시청에서는 전체 흐름을 보여 주고 세부 재생을 뒤에 둔다.')],
 'DS09': [
  ('BAJA 출발 뒤 도시 우회전, 언덕, 점프·착지와 다음 굽이로 이어진다.', '화면 왼쪽 아래 미니맵과 전방 도로·체크포인트가 동시에 보인다.', '실제 시선 추적 자료가 아니다.'),
  ('포장길에서 잔디와 흙길로 바뀌고 여러 굽이와 체크포인트, 도로 횡단을 지나간다.', '가까운 도로 판단과 멀리 이어지는 미니맵 경로를 번갈아 읽을 수 있다.', '운전자가 실제로 어느 정보를 보고 판단했는지는 추론하지 않는다.'),
  ('잔디 굽이, 체크포인트, 도로 횡단 후 다음 우회전으로 진행한다.', '각 코너의 진입과 탈출을 연속으로 보존할 수 있다.', '112.2초 이후 별도 코너와 한 번의 연속 코너처럼 이어 붙이지 않는다.'),
  ('옆 차량과 붉은 감속 경로가 보이는 진입에서 우회전하고 내리막으로 빠져나간다.', '112.2~119초는 진입·회전·탈출의 한 덩어리다.', '중간 프레임만 길게 늘려 주행 속력 또는 충돌 원인을 단정하지 않는다.'),
  ('램프 뒤 착지, BAJA 표식, 도시 우회전과 언덕·도시 굽이·잔디로 이어진다.', '가까운 차량·도로와 전체 경로가 함께 보인다.', '접촉 장면이 포함된다. 지도 설계가 충돌을 일으켰다는 실험으로 설명하지 않는다.'),
  ('치코리타·아차모가 방에서 복도로 이동하고 적과 싸운 뒤 다시 복도와 방을 오간다.', '전투 뒤 100~123초의 이동에서 지도와 실제 방·복도 연결을 관찰할 수 있다.', '지도만 보는 모드 또는 숙련도 실험이 아니다.')],
 'DS10': [
  ('뿌요 쌍을 떨어뜨려 놓고 빨강 제거 뒤 파랑 낙하와 2연쇄가 이어진다.', '낙하→배치→제거→후속 낙하를 자연 속도로 볼 수 있다.', '엔진 처리 횟수나 실제 입력 제한 시간 측정은 없다.'),
  ('추가 배치와 파랑 제거, 3연쇄, 뒤이은 초록·빨강 배치가 이어진다.', '기존 행동의 다른 결과를 관찰하기 위한 별도 사건 구간이다.', '최적화 전후의 두 실행처럼 비교하지 않는다.'),
  ('쿠파와 CPU 디디콩이 플랫폼·잡기·발사 동작을 주고받고 무대 밖으로 이어진다.', 'CPU 표기가 있으며 전투 상황과 상대 행동을 볼 수 있다.', '게임 버전·AI 수정 원인·다른 모드 파급을 확인한 자료가 아니다.'),
  ('디디콩이 무대 밖으로 나간 뒤 쿠파의 가장자리 불 공격과 통 회복으로 돌아온다.', '발사→무대 밖 이동→회복의 전후 과정이다.', '알고리즘의 의도를 실제 관찰 결과와 섞지 않는다.'),
  ('회복 뒤 공격 교환, 쿠파의 높이 이동·복귀와 다음 잡기·발사가 이어진다.', '같은 CPU 맥락의 추가 전투 사건이다.', '구형/수정판의 성능 비교라는 표기를 넣지 않는다.')],
 'DS11': [
  ('게임 내 HOW TO PLAY에서 피트 앞에 보라색 탄이 다가온 뒤 옆으로 피하고 탄이 지나간다.', '대기→옆 이동→탄 통과→자세 회복이 보인다. 약 9초의 원래 안내 정지가 포함된다.', '실제 컨트롤러 추적 기록은 없다. 원래 정지를 제거해 조작 반응 시간을 만들지 않는다.'),
  ('사격·전진·근접전·카메라 회전·피격처럼 보이는 구르기 뒤 다시 사격하고 이동한다.', '여러 행동의 전환을 보여 주는 맥락 구간이다.', '52초 전후 동작을 성공한 회피라고 단정하지 않는다.'),
  ('록맨 제로가 서기·사격·점프·낮은 대시 자세·벽 상승을 오간다.', '약 19초, 28초, 32초에 대시 자세와 이동이 보인다.', '전용 버튼의 실제 누름 기록이나 이중 탭 타이밍은 보이지 않는다.')],
 'DS12': [
  ('DUCK/JUMP 안내 옆에서 낮은 장애물로 뛰어 착지하고 다음 발판으로 이동한다.', '기본 점프의 대상과 착지 결과가 보인다.', '3초 구간이므로 긴 문장에 무목적 반복하지 않는다.'),
  ('분홍 대상에 접근하여 공중 패리를 세 번 이어 가고 오른쪽 기둥에 착지한다.', '11초 접근→12~13.4초 반응→14.1초 착지를 연결할 수 있다.', '연속 패리의 마지막 착지를 자르지 않는다.'),
  ('마리오가 낮은 표적·공중 표적·발판 위 표적을 이동과 공격으로 맞힌다.', '19초 전후 떨어진 낮은 표적에는 불꽃 투사체를 쓰는 모습이 보인다.', '전체 과제 완료 화면은 없다. 개별 행동 성공만 말한다.'),
  ('동키콩이 출발해 낮은 표적을 맞히고 높은 발판·테두리 안 표적을 이동과 공격으로 처리한다.', '캐릭터와 배치가 달라 요구되는 도달 경로도 다름을 보여 준다.', '마리오와 동일 입력·동일 레벨 통제 비교로 맞추지 않는다.'),
  ('Accord·Popoi가 교실에서 피버·연쇄·상쇄와 게이지에 대해 글로 설명한다.', '글이 나타나고 표정이 변하지만 퍼즐 조작 장면은 없다.', '읽기 중심 안내의 예시로 사용한다. 실제 퍼즐 동작 또는 학습 성공 증거로 세지 않는다.')],
}

NATIVE = {
 'DS07': {
  '02': ('0~9', '같은 출발→이동→오른쪽 약 5.81초 도착→왼쪽 약 8.67초 도착'),
  '03': ('0~6.5', '2Hz마다 왼쪽 0.5단위/오른쪽 1단위 전진. 실제 격자 0.5단위와 자막을 일치시킨다.'),
  '04': ('0~9.2', '동일 인물의 전진→좁은 뷰 밖으로 나감→넓은 뷰에는 아직 남음'),
  '05': ('0~9', '같은 세계 이동을 가까운/먼 카메라로 함께 봄. 동일 속력이라는 통제 조건 유지'),
  '06': ('0~9', '6Hz/30Hz 갱신 차이→같은 거리의 결과. 실제 게임 성능 측정이 아닌 모델'),
  '09': ('0~9', '같은 세계 속력, 보행 재생 주기 0.45/1.05 비교. 접지 차이를 발과 바닥 표시로 읽음'),
  '11': ('0~9', '거리·시간·보행의 기준 정리. 양쪽 주기는 모두 0.75이므로 변수를 바꾼 비교라고 하지 않음'),
  '12': ('0~9', '위 기준의 요약. 움직임 없는 마지막 화면으로 긴 대사를 메우지 않음')},
 'DS08': {
  '02': ('0~6', '걷기/짧은 공격→두 행동 모두 경계 밖→아래 발판 착지'),
  '03': ('0~6', '같은 공격→왼쪽 낙하, 오른쪽 전진만 경계에서 멈춤'),
  '04': ('0~10', '짧은 공격 정지와 긴 돌진 통과→각 결과 확인'),
  '05': ('0~10', '같은 전진 동작에 다른 경계 정책→정지/낙하'),
  '06': ('0~8', '시작 거리만 다르게→진행 단계에서 닿은 쪽 통과, 마무리에서 닿은 쪽 정지'),
  '07': ('0~10', '잔여 속력 1.5/0.4 비교. 느린 쪽도 약 8.55초에 경계에 닿는 과정까지 보존'),
  '08': ('0~10', '짧은 입력 정지/유지 입력 통과→착지 결과'),
  '09': ('0~10', '대각 입력 전체 중단/바깥 성분만 중단→경계 따라 이동'),
  '10': ('0~7', '방향 입력→자동/버튼 도약→다음 발판 착지. 출발과 이륙을 잘라내지 않음'),
  '12': ('0~26.5', '걷기·짧은 공격·긴 돌진 8초씩 세 시험. 세 번째 결과까지 보거나 명시된 재설정으로 세 컷 분리'),
  '13': ('0~7', '짧은 공격의 부수 전진 보호를 요약')},
 'DS09': {
  '03': ('0~11', '평면에서 겹쳐 보인 통로와 높이 차이를 본 화면에서 확인'),
  '04': ('duration-dependent', '현재 길이 27초에서 4.86~8.37/13.5~17.01초 지도 열림과 이동 정지, 닫은 뒤 이동 재개'),
  '06': ('duration-dependent', '현재 길이 28초에서 11.76~21.28초 큰 지도. 12/17/20초 위험 가림과 21.4초 지도 축소 뒤 위험을 실제 표본 확인'),
  '08': ('0~11.2; source-only correction', '밝은 출입구와 경로 길이 자동 계산을 소스에 추가. 12단위 끝에 10.58초 전후 실제 도착하는지 새 캡처 확인'),
  '09': ('0~11.2; source-only correction', '전체 경로 도착을 위해 기존 10초 캡처를 최소 11.2초로 확대. 높이 설명에는 03의 높이 예시도 연결')},
 'DS10': {
  '03': ('0~10.5', '30/60 계산 횟수→같은 틱 증가량 탓에 다른 낙하 진행→양쪽 결과'),
  '04': ('0~10.5', '같은 시작에서 빠른 쪽 약 6초, 느린 쪽 약 10초 종료'),
  '05': ('0~10.5', '낙하 속력만 고친 뒤 남아 있는 제한 시간 차이까지 읽음'),
  '06': ('0~10.5', '다른 속도의 포만감/시간 소모는 설명 모형. 역사적 코드 재현으로 표기하지 않음'),
  '07': ('duration-dependent', '현재 28초: 14.56초 같은 상태로 재시작, 16.6초 동일 낙하, 22.6초 같은 결과. 최소 23초까지 필요'),
  '10': ('0~11', 'A만 변경하려는 설정이 B까지 전파되는 장난감 모형. 실제 스매시 AI 패치 전후라고 하지 않음'),
  '11': ('0~10.5', '경과 시간 기준에서 양쪽 위치와 제한 시간 일치'),
  '12': ('0~10.5', '수정 후 같은 상태·입력·경과 시간으로 재검사'),
  '13': ('0~10', '같은 경과 시간의 결과 요약')},
 'DS11': {
  '02': ('0~10', '중립→작은/큰 입력→이동 거리 차이'),
  '03': ('0~8', '2초에 걸친 상승/0.25초 상승→걷기/대시. 입력 전후 과정을 모두 보존'),
  '04': ('0~8', '이중 탭의 놓는 순간과 방향+보조 버튼의 조합을 출발부터 보여 줌'),
  '05': ('0~10', '작은 기울임과 빠른 입력의 위치 결과'),
  '06': ('0~10 generic, 10~at-least-17 attack; source-only correction', '처음 두 문장은 일반 걷기/대시 모델. 10초 재설정 뒤 공격 창 모델: 11.3초 빠른 기울임, 13.3초 동일 공격, 5/7 논리 프레임 창에서 다른 판정. 입력 간격만 20배 확대, 공격 애니메이션은 네이티브 속도. 마지막 공격 클립 종료까지 확보'),
  '07': ('0~6.5', '대기→보라색 탄 접근→일찍 피한 쪽 통과/늦은 쪽 접촉→결과. 실제 게임 입력을 측정한 시연이 아님'),
  '08': ('0~10', '버튼의 두 상태와 스틱의 연속 입력 차이. 포인팅·모션 기기 자체 시연이 아님'),
  '09': ('0~10', '정밀한 이동과 빠른 동작 요청의 요약')},
 'DS12': {
  '03': ('0~8; source-only correction', '앞 안내는 2.5초에 사라지고 현장 안내는 실제 위치 x>=-1.1에서 등장하도록 변경. 전체 캡처 길이를 늘려도 이 차이가 사라지지 않는지 확인'),
  '04': ('0~8', '입력 확인용 빈 길/행동 결과를 요구하는 장애물과 목표를 구분'),
  '05': ('0~8; source-only correction', '조기 안내와 현장 안내를 위치/사건 기준으로 분리하고 동일 움직임의 안내 시점 비교라고 화면에 명시. 실제 학습 성과 실험으로 표현하지 않음'),
  '06': ('0~11', '자동 시범/직접 시도 실패→재설정→다시 점프→10.3초 성공 표본까지 확인'),
  '09': ('0~11', '먼저 아는 쪽 진행/다시 시도하는 쪽의 최종 목표 도달까지'),
  '10': ('0~9.8', '버튼 누르기와 목표를 달성하는 행동의 구분을 요약')},
}

BLOCKERS = {
 'DS07': ['피격을 포함한 81.5~92초를 보행 주기 증거로 쓰지 않는다.', '상하 2화면 키드 이카루스 원본 종횡비 유지. 위 화면 확대를 원래 FHD 세부라고 주장하지 않는다.', '속도계가 mph인 커비를 미터 기준으로 직접 환산하거나 게임간 실측 속도로 비교하지 않는다.'],
 'DS08': ['폭스·팔콘·메타 나이트·요시 개별 규칙은 현재 실제 마리오/쿠파 자료로 입증되지 않는다. 검증된 규칙과 명시된 Unity 모형으로 설명한다.', '컷12의 세 번째 돌진 결과를 전체 길이 또는 명시된 세 시험 분할로 보존한다.'],
 'DS09': ['소스 교정 완료·캡처 대기: route 12단위를 직접 계산하고 목적지까지 가도록 변경. 컷09 10초는 부족하므로 최소 11.2초 확보.', '소스 교정 완료·캡처 대기: 컷08/09 같은 공간의 밝은 출입구와 문턱을 추가. 머리·표식 가림과 밝은 면의 가독성 확인 필요.', '컷04/06은 전체 duration으로 사건 시점을 계산한다. PCM 뒤 길이 변경 시 지도 열림 시점도 재계산·재캡처한다.'],
 'DS10': ['컷07은 0.52*duration에 재시험한다. 8~10초 앞부분만 재생하면 같은 상태 재검증이라는 결론이 빠진다.', '뿌요/스매시 소스는 최적화 전후나 버전별 AI 동작의 증거가 아니다. 역사적 사례의 출처와 일반 모델을 구분한다.'],
 'DS11': ['소스 교정 완료·캡처 대기: 컷06 10초부터 별도 공격 입력 창 시연. 앞 두 문장/뒤 두 문장을 이 단계 경계로 PCM 바인딩한다. 입력 시간 20배 확대 표기와 설치된 펀치 두 클립의 판정 차이 표현 확인 필요.', '컷07의 실제 피트·탄 위치를 읽는 문장에는 실제 게임 화면을 배치한다. 모형과 실제 입력의 프레임 동기화를 꾸미지 않는다.'],
 'DS12': ['소스 교정 완료·캡처 대기: 컷03/05의 조기 안내는 절대 사건 시간, 현장 안내는 실제 위치로 분리. 동일 이동의 안내 시점 비교 문구를 추가했으며 실증 학습 효과 비교로 말하지 않는다.', '뿌요 21~50초는 원게임 안내 문장이지만 퍼즐 조작이 아니다. 움직이는 실플레이 시간으로 부풀리지 않는다.', '컵헤드 점프/패리 나란한 비교는 3초/4초. 짧은 쪽 마지막 정지 1초는 움직이는 소스 시간에서 제외한다.']
}

def edit_bindings(ep, bp):
    if ep == 'DS07':
        beat=bp['scenes']['09']['beats'][1]
        beat.update(window=[26,36.5],rate=.5,actionId='pit-corridor-transit',role='slowDetail',claimRelationship='observable-motion-plus-source-backed-interpretation',maxAvailableSeconds=21.0,
                    purpose='앞서 정상 속도로 본 복도 이동에서 몸·발·바닥의 상대 이동을 천천히 읽는다. 피격 동작은 섞지 않는다.')
        bp['scenes']['09']['constraints'].append('2026-12-11: 전투가 섞인 두 번째 구간을 앞서 본 복도 행동의 목적 있는 느린 관찰로 교체. 전체 21초 사용은 의무가 아니며 PCM에 맞춰 완결된 부분만 선택한다.') if not any('2026-12-11:' in x for x in bp['scenes']['09']['constraints']) else None
    if ep == 'DS08':
        beats=bp['scenes']['10']['beats']
        beats[0].update(window=[93,97.8],actionId='ocarina-stepping-crossing',maxAvailableSeconds=4.8,
                        purpose='물보라가 없는 징검돌 접근→도약→착지→둑 도착을 정상 속도로 먼저 본다.')
        beats[2].update(window=[260,265.2],actionId='ocarina-later-crossing',maxAvailableSeconds=5.2,
                        purpose='다른 위치에서 섬 접근과 작은 돌 도약·착지·둑 도착을 이어 확인한다.')
        bp['scenes']['10']['constraints'][0]='4.8초+5.2초의 온전한 건너기를 배치한다. 중간 두 문장은 Unity 자동 점프 원리로 설명하며 음성을 채우려고 실제 장면을 반복하지 않는다.'
    if ep == 'DS11':
        s=bp['scenes']['07'];old=s['beats']
        if len(old)==6:
            native=copy.deepcopy(old[0]);native['sentenceIndices']=[0,1,2]
            native['purpose']='게임 내 대기→탄 접근→옆 회피→통과→회복을 한 번 정상 재생해 세 문장의 실제 대상을 먼저 확인한다.'
            native['speechFitRequirement']='세 문장이 4.8초보다 길면 행동을 루프하지 않는다. 대기·통과 결과의 표본을 해당 설명 순간에 목적 있게 정지해 읽고 정지 시간은 explanation으로 분류한다. 최종 분할은 PCM/ASR 뒤 결정한다.'
            native['intentionalStateReading']=[{'sentenceIndex':1,'sourceTimeSeconds':9.5,'purpose':'아직 서 있는 피트와 다가온 탄','countAsMovingGameplay':False},{'sentenceIndex':2,'sourceTimeSeconds':11.5,'purpose':'옆으로 이동한 피트의 회복; 이미 사라진 탄을 새로 그리지 않음','countAsMovingGameplay':False}]
            s['supersededIncorrectPlacement']={'date':'2026-12-11','reason':'실제 피트와 보라색 탄을 가리키는 문장1/2가 Unity로 일괄 변환돼 있었음','beats':old[1:3]}
            s['beats']=[native]+old[3:]
    if ep == 'DS12':
        b=bp['scenes']['03']['beats'][0]
        b.update(sourceDisplayClass='native-game-instruction-dialogue',countAsMovingGameplay=False,ratioClassification='explanation-conservative',
                 ratioReason='Native game text presentation contains no puzzle control; retain as reading-burden evidence without padding action footage quota.')
        bp['scenes']['05']['beats'][-1]['comparison']['differentLengthsPolicy']='Play both full actions once; shorter side may hold its observed outcome. Exclude static area/time under the final chosen ratio accounting method.'

def main():
    source_revision=load(BASE/'DS07'/'native-editorial-revision-20261211.json') if (BASE/'DS07'/'native-editorial-revision-20261211.json').is_file() else None
    for ep in EPISODES:
        folder=BASE/ep;local=BASE/'local'/ep/'editorial-review-20261211'
        contacts=load(local/'contacts.json');assert len(contacts)==len(OBS[ep])
        registry=load(folder/'source-review.json');bp=load(folder/'edit-blueprint.json')
        narration_hash=sha(folder/'narration.json');assert bp['narrationSha256']==narration_hash
        rows=[]
        for c,(action,shown,limit) in zip(contacts,OBS[ep]):
            assert c['sourceSha256']==registry[c['source']]['sha256']
            assert Path(c['file']).is_file() and Path(c['image']).is_file()
            rows.append(dict(source=c['source'],window=c['window'],sourceSha256=c['sourceSha256'],dimensions=c['dimensions'],contactSheet=c['image'],
                             observation=action,visibleEvidence=shown,limits=limit,visualSamplesReviewed=True,continuousPlaybackReviewed=False,audioListened=False,
                             firstPassRate=1,slowReplayOnlyAfterNative=True))
        edit_bindings(ep,bp)
        bp['editorialObservationFile']='editorial-observation-20261211.json'
        bp['pcmBindingPreparationFile']='editorial-preparation-20261211.json'
        bp['editorialStatus']='CPU source samples and sentence matching reviewed; current Unity capture, exact speech fit and final comprehension review pending'
        save(folder/'edit-blueprint.json',bp)
        unity=load(folder/'unity-scene-plan.json')
        for sid,scene in unity['scenes'].items():
            if sid in bp['scenes']:
                current_beats=bp['scenes'][sid]['beats']
                scene['existingEditorialBeats']=copy.deepcopy(current_beats)
                refs=[]
                for beat in current_beats:
                    for ref in [beat, beat.get('comparison', {})]:
                        key=ref.get('source');window=ref.get('window')
                        if key not in registry or not window:continue
                        record=dict(source=key,start=window[0],end=window[1],rate=ref.get('rate',1),role=ref.get('role','paired-context'),
                                    evidenceStatus='CPU current-source samples reviewed; continuous final A/V pending',sourceSha256=registry[key]['sha256'],purpose=ref.get('purpose',beat['purpose']))
                        if record not in refs:refs.append(record)
                scene['independentFootageRefs']=refs
                if (ep,sid) in [('DS07','09'),('DS08','10'),('DS11','07')]:
                    for coverage in scene.get('sentenceCoverage',[]):
                        matched=next(b for b in current_beats if coverage['sentenceIndex'] in b['sentenceIndices'])
                        coverage['rendererForSentence']='independent-gameplay' if matched['kind']=='game' else matched['kind']
                        coverage['visual']=matched['purpose']
                        if matched['kind']=='game':
                            coverage['sourceWindow']=matched['window']
                            coverage.pop('unitySceneId',None)
                        else:coverage['unitySceneId']=matched['unitySceneId']
            if sid in NATIVE[ep]:
                scene['editorialEventReview']={'date':'2026-12-11','suggestedWindowSeconds':NATIVE[ep][sid][0],'requiredVisibleSequence':NATIVE[ep][sid][1],
                    'basis':'Current source inspection plus historical native-v4 sampled images; not fresh motion review','durationLocked':False}
        unity['editorialObservationFile']='editorial-observation-20261211.json'
        unity['openEditorialCorrections']=BLOCKERS[ep]
        save(folder/'unity-scene-plan.json',unity)
        native_records=[]
        for p in sorted(local.glob('native-v4-*.json')):
            native_records.extend(load(p))
        observation={'schemaVersion':1,'episode':ep,'date':'2026-12-11','status':'CPU editorial samples inspected; pending current motion and A/V review',
          'narrationSha256':narration_hash,'sourceRegistrySha256':sha(folder/'source-review.json'),
          'sources':rows,'historicalNativeSamples':native_records,'nativeSamplesVisuallyReviewed':True,
          'nativeSamplesAreCurrentSourcePass':False,'lateEventSupplement':str(BASE/'local'/'DS07'/'editorial-review-20261211'/'native-late-events.jpg') if ep in ['DS09','DS10','DS12'] else None,
          'pendingSourceRevision':source_revision if ep in ['DS09','DS11','DS12'] else None,
          'openCorrections':BLOCKERS[ep],
          'audioStatus':'Not listened in this CPU audit. Preserve pending rights/nativeAudioReview flags; no automatic mute or sound clearance.',
          'claims':{'continuousPlaybackPassed':False,'finalRenderPassed':False,'comprehensionPassed':False,'humanApproved':False,'ratioMeasured':False}}
        save(folder/'editorial-observation-20261211.json',observation)
        mapping=[]
        for sid,s in bp['scenes'].items():
            for i,b in enumerate(s['beats']):
                item={k:copy.deepcopy(b[k]) for k in ['sentenceIndices','kind','source','window','rate','unitySceneId','purpose','role','comparison','intentionalStateReading','speechFitRequirement','countAsMovingGameplay','ratioClassification'] if k in b}
                item.update(scene=sid,beatIndex=i)
                if b.get('source') in registry:item['sourceSha256']=registry[b['source']]['sha256']
                mapping.append(item)
        preparation={'schemaVersion':1,'episode':ep,'stage':'ready-for-measured-PCM-binding-after-open-visual-corrections','narrationSha256':narration_hash,
          'blueprintSha256':sha(folder/'edit-blueprint.json'),'unityPlanSha256':sha(folder/'unity-scene-plan.json'),
          'sentenceBindings':mapping,'nativeEventRequirements':{sid:{'windowHint':v[0],'sequence':v[1]} for sid,v in NATIVE[ep].items()},
          'timingContract':{'finalDurationSeconds':None,'ratio':{'actual':.6,'explanation':.4,'measured':False},'targetFPS':60,
            'steps':['Load latest narration SHA and measured PCM/caption readback, do not reuse estimated duration.',
                     'Align each sentence exactly once; choose complete native before/action/result and then justified detail replay.',
                     'Current Unity source fixes and a fresh native capture must pass before using the event hints.',
                     'Recompute duration-relative reset/map events whenever capture duration changes.',
                     'Derive frame counts from actual audio. Count intentional still reading separately; never fill quota with loops or endpoint freeze.',
                     'If exact 60:40 is unsupported, acquire another concept-matched action or useful comparison before assembly.',
                     'Inspect continuous joins and synchronized game sound; final encoded and comprehension review remain separate.']},
          'sharedBaseOrDS01DS02Modified':False,'ownedDs0712StageSourceModified':source_revision is not None,
          'pendingSourceRevision':source_revision if ep in ['DS09','DS11','DS12'] else None,
          'newGpuWorkStarted':False,'finalMasterCreated':False}
        save(folder/'editorial-preparation-20261211.json',preparation)
        print(ep,len(rows),'observed windows;',len(mapping),'sentence beat bindings; final ratio unmeasured',flush=True)

if __name__=='__main__':main()
