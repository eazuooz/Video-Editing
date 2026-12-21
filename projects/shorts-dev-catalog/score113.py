"""Keep heights in the wave model's units until the very last display step."""
from math import isclose
import ripple113 as model
from clock113 import require


def signed(mm):
    return '0.00' if abs(mm)<.005 else f'{mm:+.2f}'


def values(row):
    i,t=row['id'],row['frame']
    panels=row['panels']
    runs=tuple(p['run'] for p in panels)
    require(runs==model.runs(i) and row['view']==model.VIEWS[i] and
            model.CLOCK[i][0]<=t<=model.CLOCK[i][1] and row['sectionScale']==20,'Wrong model')
    h=tuple(model.gauge(k,t) for k in runs)
    require(h==tuple(p['centreMm'] for p in panels),'Reading drift')
    for p,value in zip(panels,h):
        if 'partsMm' in p:
            right='lateRightOnly' if p['run']=='latePair' else 'rightOnly'
            require(p['partsMm']==[model.gauge('leftOnly',t),model.gauge(right,t)] and
                    isclose(sum(p['partsMm']),value,abs_tol=1e-10),'Superposition mismatch')
    return h


def cross_section(row):
    i=row['id']
    if i<=15:
        a,b=row['markers']
        return f"발밑 {signed(a['heightMm'])}   둘레 {signed(b['heightMm'])} mm"
    p=row['probe']
    mean=sum(p['neighbours'])/4
    require(len(p['neighbours'])==4 and isclose(p['current']+p['inertia']+p['push'],
            p['following'],abs_tol=1e-10),'Neighbor rule')
    if i in (16,17):
        return '점이 찍힌 칸과 옆 네 칸을 비교해요'
    if i in (18,19):
        return f"이 칸 {signed(p['current'])}   이웃 평균 {signed(mean)} mm"
    if i<=22:
        return ' → '.join(signed(p[k]) for k in ('previous','current','following'))+' mm'
    return '고리가 커지며 바깥 칸도 움직여요'


def bands(row):
    i,t=row['id'],row['frame']
    h=values(row)
    reading=tuple(signed(v)+' mm' for v in h)
    if i<=5:
        return ('직접 만든 수영장',),('가운데 물 높이를 비교해 볼게요',)
    if i<=8:
        require(row['panels'][0]['sprayXYZ']==row['panels'][1]['sprayXYZ'],'Unequal spray')
        return ('물방울만','물방울과 물결'),('수면 고정','수면도 움직임')
    if i<=11:
        return ('수영장을 위에서 보면',),('한 칸의 가로와 세로는 5 cm',)
    if i<=23:
        return ('직전  →  지금  →  다음' if 20<=i<=22 else '아래 단면은 높이만 20배 확대',),(cross_section(row),)
    if i<=26:
        n=sum(p['waterTick']<=t for p in row['panels'][0]['contacts'])
        return ('위에서 본 물결',),(f'착지 {n}번   처음 생긴 원은 그 자리에',)
    if i<=45:
        what='한 명' if i<=32 else '두 명 동시' if i<=36 else '오른쪽 0.15초 늦게'
        clock='착지 전' if t<0 else f'첫 착지 후 {t/60:.2f}초'
        top=(what+'   '+clock,)
        if i in (35,36,40,41,42):
            a,b=row['panels'][0]['partsMm']
            if i in (36,42):
                # The rounded display operands may not add to the rounded height.
                return top,('합친 높이  '+reading[0],)
            if i==40:
                return top,(f'왼쪽 물결  {signed(a)} mm',)
            if i==41:
                return top,(f'오른쪽 물결  {signed(b)} mm',)
            return top,(f'왼쪽 {signed(a)}   오른쪽 {signed(b)} mm',)
        return top,('가운데  '+reading[0],)
    if i<=48:
        on=t<model.SPRAY_OFF
        require(row['panels'][1]['sprayOn']==on and not row['panels'][0]['sprayOn']
                and h[0]==h[1],'Surface comparison')
        return ('물방울 끔','물방울 켬' if on else '물방울 끔'),reading
    return ('동시에 착지','0.15초 차이'),reading
