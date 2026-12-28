"""GR17. Match camera pairs, isolate the rim of the opening and replay a clearance test."""
from early import Frame, G, M, R, Y, WHITE, GRID, clamp

REFERENCE_SECONDS = {f'{i:02d}':sec for i,sec in enumerate(
    (15,18,18,17,16,18,17,18,17,18,18,18,17,18,20,17,10),1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
HEAD = ["왜 톱으로 자른 것 같을까","벽 한 장에 무슨 문제가 있었을까","자를 대고 그은 선","뾰족하게만 하면 될까","쇠판처럼 구부러진 이유","세 방향 중 어디를 바꿨을까","멀리서는 네모로 보인다","어느 쪽이 더 부러져 보이나요?","반대편에서 본 단면","가장 길게 남은 한 조각","나무 끝이 길을 막는다","화면 위에 요청을 적는 이유","어느 쪽이 정답일까","한 번 더 고칠 때 드는 시간","한 번에 크게 바꿔 달라고 할 때","두 사람이 같이 확인할 한 장면","한 장면을 고치는 순서"]
STILL = 119 / 60


def audio_windows(scene):
    return ()


def time_at(s,t):
    n = 2 if s=='17' else 4
    marks = CUE_FRAMES.get(s) or [round(j*60*REFERENCE_SECONDS[s]/n) for j in range(n)]
    k = sum(round(t*60)>=a for a in marks[1:])
    return k, max(0,t-marks[k]/60)


def single(f,im,label,box=FULL):
    f.pic(408,169,1104,621,im,box)
    f.text(960,839,label,38)


def pair(f,a,b,labels):
    for x,c,im,label in zip((84,988),(Y,G),(a,b),labels):
        f.text(x+424,205,label,37,c)
        f.pic(x,258,848,477,im,FULL)


def mark(f,x,y,r=50):
    # A dark rim keeps the ring legible over the bright sky and the wood.
    for rad,c in ((r+3,(28,22,27)),(r-3,(28,22,27)),(r,Y)):
        f.dot(x,y,c,rad,True)


def rule(f,x,y,w):
    f.line(x,y,x+w,y,(33,23,30),13)
    f.line(x,y,x+w,y,Y,6)


def grain(f,s,k,tau,t,take):
    if s=='01':
        if k==0:
            single(f,take(0,t),'벽이 무너진 자리에는 무엇이 남을까요?')
        elif k==1:
            single(f,take(8),'공이 지나간 뒤에 남은 모양')
        else:
            single(f,take(6),'같은 크기의 벽  ·  다른 단면')
            if k==3:
                rule(f,728,344,464)
    elif s=='02':
        if k<2:
            single(f,take(6, .42*t),'벽을 뚫고 지나갈 만한 구멍')
        else:
            pair(f,take(6),take(1),('요청  ·  더 실감 나게','어디가 어색한가요?'))
            if k==3:
                rule(f,1236,486,336)
            f.note('한 곳을 골라서 부탁해 봅시다.')
    elif s=='03':
        if k<2:
            single(f,take(1),'판자 두 장의 끝을 따라가 보세요.')
            # The join is visible in both the cut and the grain.
            mark(f,790,454)
            if k==1:
                mark(f,1045,454)
        elif k==2:
            single(f,take(6),'나무가 끊긴 자리에 긴 직선이 남았습니다.')
            rule(f,728,344,464)
        else:
            pair(f,take(1),take(2),('한 줄로 잘린 끝','나뭇결을 따라 남긴 가시'))
            f.note('끝을 뾰족하게 만들면 충분할까요?')
    elif s=='04':
        if k==3:
            pair(f,take(2),take(3),('간격이 일정한 끝','길이와 간격을 바꾼 끝'))
            f.note('옆 판자까지 같은 무늬가 이어지나요?')
        else:
            single(f,take(2),'가시와 가시 사이를 보세요.')
            if k:
                # Two equally spaced samples grow into a row.
                for x in (704,745,789,833,873,914,954,994,1036,1081)[:3 if k==1 else 10]:
                    f.line(x,548,x,590,(17,25,34),9)
                    f.line(x,548,x,590,Y,5)
    elif s=='05':
        u=min(3.9,(t%8)*.66)
        pair(f,take(4,u),take(5,u),('앞뒤로 꺾인 끝','판자 두께 안에서 갈라진 끝'))
        f.note('옆에서 보면 재료가 어떻게 느껴지세요?')
    else:
        if k<2:
            pair(f,take(3),take(5,3.85),('앞에서 본 모양','비스듬히 본 두께'))
            f.note('종이 가장자리를 손으로 찢어 보면 어떨까요?')
        else:
            single(f,take(5,(t%8)*.57),'폭과 높이는 달라져도 판자의 두께는 그대로입니다.')

def view(f,s,k,tau,t,take):
    if s=='07':
        if k==0:
            pair(f,take(2),take(7),('잘린 부분 확대','플레이 거리'))
        else:
            single(f,take(7),'잘린 부분 전체를 이어 보세요.')
            if k>=2:
                for y in (348,627):
                    rule(f,728,y,464)
            return
        f.note('잘게 깎은 흔적이 얼마나 남을까요?')
    elif s=='08':
        pair(f,take(7),take(8),('끝을 줄 맞춰 깎았을 때','판자마다 길이를 달리했을 때'))
        if k<2:
            for x,y in ((1344,412),(1497,416))[:1+k]:
                mark(f,x,y,34)
        f.note('나무에 힘이 가해졌다는 느낌이 드는 쪽을 골라 보세요.')
    elif s=='09':
        if k==0:
            single(f,take(9,tau),'반대편에서 본 나뭇결')
        else:
            pair(f,take(3),take(9),('공이 날아온 쪽','벽 뒤에서 본 모습'))
            if k==3:
                mark(f,1176,523)
            f.note('구멍 너머의 배경과 빛도 달라집니다.')
    elif s=='10':
        u=0 if k<2 else tau if k==2 else 3.75
        single(f,take(10,u),'가운데 조각의 길이에 주목하세요.' if k<2 else '닿기 직전에서 멈추도록 설정한 공')
        if k in (0,3):
            mark(f,954,393,65)
    elif s=='11':
        u=[0,tau,3.9,tau*.65][k]
        pair(f,take(10,u),take(11,u),('아래로 길게 남은 끝','조금 잘라 낸 끝'))
        if k==0:
            for x,y in ((504,431),(1408,391)):
                mark(f,x,y,49)
        f.note(('가운데 조각의 높이를 바꿨습니다.','공의 크기와 높이는 양쪽이 같습니다.','왼쪽은 걸림  ·  오른쪽은 통과','그림만 보고 지나갈 틈을 알 수 있을까요?')[k])


def review(f,s,k,tau,t,take):
    if s=='12':
        single(f,take(6 if k<2 else 8),
               ('어디를 어떻게 바꿀까요?','표시한 선을 따라 높이를 바꿔 주세요.',
                '가운데는 공이 지나갑니다.','남길 모양과 비울 자리를 함께 표시합니다.')[k])
        if k:
            rule(f,728,344,464)
        if k>=2:
            mark(f,960,506,88)
    elif s=='13':
        if k==0:
            single(f,take(3,tau),'작업자가 가져온 다른 모양')
        else:
            pair(f,take(8),take(11,tau if k==2 else 3.75),('부러진 나뭇결이 보이나요?','지나갈 자리가 있나요?'))
            f.note('처음 그린 선을 그대로 따르지 않아도 두 조건이 맞으면 됩니다.')
    elif s in ('14','15'):
        if s=='14' and k==3:
            pair(f,take(10,tau),take(11,tau),('진행을 막는 조각','통과가 가능한 길이'))
            f.note('다음 방까지 갈 수 있도록 이 조각부터 고칩니다.')
            return
        if s=='14':
            shots=(3,8,11)
            names=('가까이서 단면','멀리서 구멍','실제 통과')
            note='수정 한 번에 다시 확인할 세 장면'
        else:
            shots=(1,2,3)
            names=('직선','간격이 같은 톱니','길이가 다른 나뭇결')
            note='세 가지 중에 어느 쪽이 적당할까요?' if k<3 else '비교해 볼 실험이라고 처음부터 설명해 주세요.'
        for i,(shot,label) in enumerate(zip(shots,names)):
            x=84+594*i
            im=take(shot,tau if shot==11 else STILL)
            f.pic(x,325,560,315,im,FULL)
            f.text(x+280,233,label,37,(Y,WHITE,G)[i])
            if k or not i:
                f.line(x,678,x+560,678,G if i==min(k,2) else GRID,6)
        f.note(note)
    elif s=='16':
        u=(t if k<2 else tau*.6)
        if k==1:
            pair(f,take(0,76/60),take(0,3.7),('공이 벽을 통과하는 순간','공이 떠난 뒤 남은 자국'))
            f.note('무엇을 먼저 보고 계셨나요?')
        else:
            single(f,take(0,3.7 if k==3 else u),'같은 거리에서 다시 확인해 보세요.')
    else:
        pair(f,take(8),take(11,t if k==0 else tau),('남은 자국을 지정하기','비워야 할 공간 확인하기'))
        f.note('마지막 판단은 플레이할 거리에서 함께 합니다.')


def render(scene,progress,grab):
    t=round(progress*REFERENCE_SECONDS[scene]*60)/60
    k,tau=time_at(scene,t)
    f=Frame(HEAD[int(scene)-1],'얌얌코딩  ·  유니티 목재 공방')

    def take(i,sec=STILL):
        return grab('wall',4*i+min(239/60,max(0,sec)))

    fn=grain if scene<='06' else view if scene<='11' else review
    fn(f,scene,k,tau,t,take)
    return f.im
