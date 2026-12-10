"""Authored complete KO/EN sentence units; no word-count cuts or elided speech."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parents[1];R=P.parents[1]
sys.path.insert(0,str(R/'projects/animation-breaking-down-attack-animations/production/grid-v1'))
import caption_pipeline as cp
REASONS=[
 '설치 완료와 추가 대기라는 조건, 그 이유를 묻는 질문을 함께 유지',
 '하나의 장면 데이터가 여러 셰이더를 거쳐 화면이 되는 관계 유지',
 '입체 공간의 정점을 평평한 화면에 배치한다는 정의 유지',
 '기둥의 거리 조건과 투영 결과, 클립 공간 이후 변환 순서 유지',
 '움직이는 뼈대와 따라가는 피부 표면의 관계 유지',
 '뼈의 영향 비율과 표면 변형, 스키닝 실행 위치의 조건 유지',
 '정점 세 개의 연결로 삼각형 표면을 구성한다는 정의 유지',
 '픽셀 중심이 삼각형 안에 있다는 샘플 선택 조건 유지',
 '픽셀 셰이더와 프래그먼트 셰이더의 명칭 및 색 계산 역할 유지',
 'UV 좌표의 가로·세로 값과 텍스처 위치의 대응 관계 유지',
 '꼭짓점 값으로 내부 샘플 값을 보간하고 무늬를 읽는 관계 유지',
 '표면 방향이 광원을 향하는 정도와 밝기의 인과 관계 유지',
 '픽셀 계산으로 평평한 창문에 방을 표현하거나 일부 표면을 버리는 예 유지',
 '깊이 검사를 끈 조건과 벽 뒤 캐릭터가 앞에 나타나는 결과 유지',
 '먼 배경부터 덮는 순서와 가려진 색 계산의 중복 관계 유지',
 '이전 표면과 새 표면의 가까움을 비교하기 위한 깊이 저장 유지',
 '깊이 비교 조건과 저장값 갱신, 설명 모형의 거리 규약 유지',
 '깊이 비교를 색 계산보다 앞당겨 작업을 줄이는 관계 유지',
 '동일 카메라·불투명 물체·변경된 순서라는 비교 조건 유지',
 '많은 데이터에 같은 규칙을 적용하는 컴퓨트 셰이더의 역할 유지',
 '중앙 충격과 이웃 높이 반응, 다음 높이 계산 입력을 함께 유지',
 '읽는 표와 쓰는 표 분리 및 모든 칸 갱신 후 교체라는 조건 유지',
 '같은 높이표가 표면 위치와 기울기·빛 계산으로 전달되는 관계 유지',
 '완성된 화면을 다시 입력 이미지로 읽는 후처리의 정의 유지',
 '밝은 부분 선택·퍼뜨림·원본 합성이라는 블룸 처리 순서 유지',
 '초점 거리에서 벗어난 부분을 깊이에 따라 흐리는 조건 유지',
 '한 장면의 여러 셰이더와 플레이어 PC의 컴파일 질문 연결 유지',
 'GPU 제조사·세대·드라이버라는 실행 환경의 조건 유지',
 '중간 표현과 드라이버 변환, 셰이더·상태를 묶는 PSO 정의 유지',
 '필요한 효과가 나타나기 전 코드 준비 여부와 프레임 지연의 관계 유지',
 '준비하는 시점을 앞당겨 플레이 중 끊김을 줄이는 목적 유지',
 '환경 변경에 따른 캐시 호환성 확인과 필요한 재준비 조건 유지',
 '셰이더의 역할과 내 GPU용 실행 준비라는 마지막 질문의 답 유지',
]
def main():
 draft=json.loads((P/'production/caption-draft.json').read_text('utf8'));font=cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500);rows=[]
 for g,reason in zip(draft['groups'],REASONS,strict=True):
  units=[]
  for item in g['units']:
   pairs=[{**item,'twoLineReason':reason}]
   if (g['id'],item['sentence'])==('R13',1):
    k=item['ko'].index('매핑,')+len('매핑,');e=item['en'].index(', and dissolve')+1
    pairs=[{'sentence':1,'ko':item['ko'][:k].strip(),'en':item['en'][:e].strip(),'twoLineReason':reason},{'sentence':1,'ko':item['ko'][k:].strip(),'en':item['en'][e:].strip(),'twoLineReason':reason}]
   cp.partition_pair(item['ko'],item['en'],font,pairs)
   units.extend(pairs)
  rows.append({'id':g['id'],'units':units})
 out={'policy':'Complete authored sentences; only the paired interior-mapping/dissolve enumeration is split at its semantic boundary. Two-line units preserve their own condition and predicate.','groups':rows}
 (P/'production/caption-units.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print('Validated',sum(len(g['units'])for g in rows),'complete paired caption units')
if __name__=='__main__':main()
