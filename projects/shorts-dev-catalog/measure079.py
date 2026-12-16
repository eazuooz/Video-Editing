"""Reconstruct all 158400 paper offsets without launching the timed C# program."""
from series import P,Q,W,sha,read
from festival079 import interpret
import numpy as np

def inspect_measurements():
    root=Q/'079'
    path=root/'festival079-f4e384e59b931a7d.json'
    folder=W/path.stem
    r=read(path)
    assert sha(path)=='5ba75ca742f93df4f8ee07ed30f63a7afcea0c93490f30e9d1b6f12b4d82a29c'
    assert sha(folder/'paper.cs')==r['inputs']['model']==sha(P/'Festival079.cs.txt')
    assert sha(folder/'timing.csv')==r['measured'] and sha(folder/'sway.exe')==r['binary']
    a=interpret((folder/'timing.csv').read_text().splitlines())
    assert a==r['results']

    seed=79
    phases=[]
    for _ in range(2475):
        seed=(seed*1664525+1013904223) % 2**32
        phases.append(seed>>14)
    step=(np.array(phases)[None,:]+3181*np.arange(64)[:,None]) % (2**18)
    ideal=np.sin(2*np.pi*step/2**18)
    x=(step/2**17-1).astype('float32')
    values=[np.sin(2*np.pi*(step//256)/1024).astype('float32'),ideal.astype('float32'),-4*x*(1-np.abs(x))]
    checks=[]
    for kind,(source,vals) in enumerate(zip(a['accuracy'],values,strict=True)):
        delta=np.abs(vals-ideal)
        assert abs(float(delta.max())-source['worst'])<1e-10
        assert abs(float(delta.mean())-source['mean'])<1e-10
        assert abs(float(vals.sum(dtype='float64'))-source['checksum'])<1e-5
        f,i=np.unravel_index(np.argmax(delta),delta.shape)
        checks.append(dict(method=a['durations'][kind]['method'],frame=int(f),index=int(i),
            angleStep=int(step[f,i]),ideal=float(ideal[f,i]),actual=float(vals[f,i]),
            maxPixelsAt120=float(delta.max()*120)))
    durations=[{k:v for k,v in row.items() if k!='trials'} for row in a['durations']]
    assert all(len(row['trials'])==31 for row in a['durations'])
    return dict(n=79,measurement=sha(path),measurementPath=path.name,source=r['inputs'],raw=r['measured'],
        reference=sha(P/'trials/079-reference-listening.json'),checks=checks,durations=durations,
        samplesPerTrial=a['casesEach'],clock=a['rate'],layoutBytes=a['layoutsBytes'],scope=a['scope'],
        method='2,475장 × 64프레임을 31회 재서 한 프레임당 중앙값을 대조했다. 준비 3회는 제외했다. 양쪽에서 같은 초기 위상과 시간 간격을 썼다. 표는 한 벌을 공유하거나 같은 표의 복사본을 조각마다 하나씩 섞어서 읽었다.',
        conclusion='표의 중앙값은 5.84에서 7.26마이크로초로 늘었지만 두 경우 모두 가장 빨랐다. 분포가 겹쳐 배치에 의한 지연으로 단정하지 않는다. 최대 오차는 근사가 약 6.72픽셀, 표가 약 0.73픽셀이었다. 기준 진폭은 좌우 각각 120픽셀이다.',
        contrast='참고 실험에서는 두 번째 조건에서 순위가 뒤집혔다. 여기서는 순위가 유지됐다. 실험 대상과 기기, 표의 크기가 달라 같은 결과를 전제하지 않는다.',
        limits='로컬 Mono의 단일 스레드 코드다. 전체 게임 속도나 폴가이즈의 내부 구현을 측정하지 않았다. CPU 시간은 별도 클록으로 잰 해당 구간 경과 시간이다.')
