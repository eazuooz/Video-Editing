"""026. Hold the die faces fixed. Vary when the key can still move."""
from decisions import *

door='003/EA03_Prop_House_Door_01a.fbx'
treasure='003/EA03_Prop_Container_Chest_01a.fbx'
coin='085/Coin.fbx'
def test_rules():
 rows=[]
 # A fair die. Before the reveal the key is irrevocable in the second run.
 for pip in range(1,7):
  open_door='left' if pip%2 else 'right'
  rows.append(dict(pip=pip,openDoor=open_door,choiceAfter=open_door,afterWin=True,
                   lockLeftWin=open_door=='left',lockRightWin=open_door=='right',
                   safeSteps=1,riskySteps=2 if open_door=='left' else 0))
 assert [r['pip'] for r in rows if r['lockLeftWin']]==[1,3,5]
 assert [r['pip'] for r in rows if r['lockRightWin']]==[2,4,6]
 assert sum(r['riskySteps'] for r in rows)==sum(r['safeSteps'] for r in rows)==6
 assert sum(r['riskySteps']>=1 for r in rows)==3 and all(r['safeSteps']==1 for r in rows)
 assert rows[3]['choiceAfter']=='right' and not rows[3]['lockLeftWin'] and rows[3]['lockRightWin']
 return rows

def inputs():
 assets={}
 for key in [door,treasure,coin]:
  path,=locate('Unity',key)
  assets[key]=dict(path=path,sha256=sha(R/path))
 return dict(engine=inventory(),assets=assets)
if __name__=='__main__':
 m=P/'trials/026-reference-listening.json'
 assert sha(m)=='88397422dd1cf3f748c5e7b790e8399f1429a18be9a988cd6ec82ce34683cc8a'
 report=P/'trials/026-doors.json'
 doc=dict(n=26,observations=sha(m),model=sha(Path(__file__)),inputs=inputs(),outcomes=test_rules(),
          held='공정한 주사위 하나에서 홀수면 왼쪽, 짝수면 오른쪽 문이 열린다. 두 번 다 4를 보여 주며 선택을 확정할 때 아는 정보만 비교한다.',
          limit='결과에 맞춰 문을 고르면 여섯 면 모두 성공한다. 결과를 모른 채 한쪽에 고정하면 세 면만 성공한다. 보이는 확률이 같아도 선택 전략이 달라지면 승률은 달라진다.',
          alternative='미리 고정해도 네 번째 눈에 오른쪽을 골랐다면 이긴다. 실패의 원인은 항상 틀리는 규칙이 아니라 고를 때 정보가 부족했던 점이다.',
          goal='한 칸만 더 가면 도착하는 경우에 한정한다. 확정 한 칸과 홀수 두 칸·짝수 영 칸의 평균은 같아도 이번에 도착할 확률은 다르다.',
          capture=False,gameMechanicClaim=False,humanApproval=False)
 if not report.exists():store(report,doc)
 assert read(report)==doc
 print(sha(report))
