"""Reproducible timing and causality tests for 021. No live traffic or engine footage."""
from decisions import *
from copy import deepcopy
def claim(order):
 key=(0,0);held=None;decisions=[]
 offers={'orange':(1,0),'mint':(0,1),'away':(3,0)}
 for courier in order:
  p=offers[courier];close=sum((a-b)**2 for a,b in zip(key,p))<=1
  ok=held is None and close
  if ok:held=courier
  decisions.append([courier,close,ok,held])
 return decisions
def step(p,d,locked):
 x,y=p
 if d=='right':
  if locked and x==1:return p
  return (x+1,y)
 if d=='up':return (x,y+1)
 raise ValueError(d)
def correction():
 # The door separates x=1 and x=2. Only the server knows it closed before move 7.
 inputs={7:'right',8:'up'}
 server=local=(1,0);auth={};pred={}
 for i,d in inputs.items():
  server=step(server,d,True);auth[i]=server
  local=step(local,d,False);pred[i]=local
 ack=7;replayed=auth[ack];history=[]
 for i,d in inputs.items():
  if i>ack:
   replayed=step(replayed,d,True);history.append(i)
 assert pred[8]==(2,1) and auth[7]==(1,0) and replayed==auth[8]==(1,1) and history==[8]
 return dict(initial=[1,0],closedBetweenX=[1,2],commands=inputs,authoritative=auth,predicted=pred,ack=ack,replayed=history,after=replayed,
  waitExample=dict(rate=60,pressed=0,reply=12,immediate=0,simulated=True))
def stateHash(cells):
 return hashlib.sha256(json.dumps(cells,separators=(',',':')).encode()).hexdigest()
def simulation(order):
 # The 20 x 10 group advances as a formation. Only the shared turn, group ID and destination change.
 people=[(k%20,k//20) for k in range(200)]
 snapshots=[];goal=None
 for t in range(25):
  if t==order['turn']:
   assert order['group']==1
   goal=order['target']
  if goal is not None:
   people=[(x+(x<goal[0]+k%20),y+(y<goal[1]+k//20))for k,(x,y)in enumerate(people)]
  assert len(set(people))==200
  snapshots.append(dict(turn=t,digest=stateHash(people),lead=people[0],last=people[-1]))
 return snapshots
def bonus(calls):
 # Two numbers show whether the next draw changed after an extra call.
 numbers=[3,8,1,9];cursor=0;results=[]
 for c in calls:
  if c=='bird-private':
   results.append(dict(tag=c,value=7));continue
  v=numbers[cursor];cursor+=1
  results.append(dict(tag=c,value=v,units=(2 if v>=7 else 1) if c=='crate' else None))
 return [r['units'] for r in results if r['tag']=='crate'],results
def lockstep(delivery):
 # Logical turn 2 is blocked until the last command arrives. Wall slots are not video frames.
 t=0;log=[]
 for slot in range(7):
  run=t!=2 or slot>=delivery;log.append([slot,t,run])
  if run:t+=1
 return log
def tests():
 a=claim(['away','orange','mint']);b=claim(['mint','orange'])
 assert [r[-2]for r in a]==[False,True,False] and b[-1][-1]=='mint'
 order=dict(group=1,turn=2,target=[17,0])
 left=simulation(order);right=simulation(deepcopy(order));late=simulation(dict(order,turn=3))
 assert left==right and left[1]==late[1] and left[2]!=late[2] and left[-1]['lead']==(17,0)
 draws=[bonus(v)for v in [['crate','crate'],['crate','bird','crate'],['crate','bird-private','crate']]]
 assert [t[0]for t in draws]==[[1,2],[1,1],[1,2]]
 normal=lockstep(1);behind=lockstep(4)
 assert [r[0]for r in behind if not r[2]]==[2,3] and all(r[2]for r in normal)
 return dict(requests=a,reversed=b,correction=correction(),order=order,pairedTurns=left,differentOn=[i for i,(x,y)in enumerate(zip(left,late))if x!=y],
  bonus=draws,turns=dict(onTime=normal,late=behind))
def main():
 p=P/'plans/021.json';proof=P/'trials/021-input.json'
 assert sha(p)==read(proof)['draft'] and all(r['inputsFound'] for r in check(21,read(p),inventory()))
 data=tests();path=W/('courier-'+sha(Path(__file__))[:16]+'.json')
 if path.exists():assert read(path)==json.loads(json.dumps(data))
 else:store(path,data)
 store(P/'trials/021-couriers.json',dict(script=sha(p),input=sha(proof),model=sha(Path(__file__)),result=path.as_posix(),resultSha=sha(path),observations=[
 '거리 밖 요청이 먼저 도착해도 열쇠는 남는다. 두 유효한 요청은 순서를 바꾸면 다른 한 명만 받는다.',
 '7번 입력까지만 확인한 뒤 8번만 재적용하면 문 앞 위 칸으로 간다. 아래쪽 즉시 이동과 위쪽 12프레임 지연은 실험에서 정한 값이다.',
 '정수 좌표와 고정 갱신 순서로 200명씩 두 벌을 따로 계산했다. 총 25개 시점의 위치 해시가 전부 같았다. 실행 차례 하나를 늦추면 두 번째 차례부터 어긋난다.',
 '수열 3, 8, 1, 9에서 7 이상만 두 배 보상이다. 소리에 한 숫자를 쓰면 두 번째 상자가 2개에서 1개가 된다. 별도 수열을 쓰면 일치한다.',
 '도착 시점을 바꾸자 두 차례에 해당하는 시간 동안 논리 시계가 멈추고 이후 같은 차례부터 이어졌다. 실제 통신 비용 측정은 아니다.'],network=False,engine=False,humanApproved=False))
 print(path,sha(path))
if __name__=='__main__':main()
