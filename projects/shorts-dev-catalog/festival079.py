"""Run a local paper-sway benchmark in the Unity installation's standalone Mono."""
from decisions import *
from statistics import median
import csv, math

key='f4e384e5ac535843348027e31df2e816c3bec21a4168311bda00c9c7cfec9d39'
root=Q/'079'
sourcepath=P/'Festival079.cs.txt'

def interpret(lines):
    setup,*body=list(csv.reader(lines))
    assert setup[:5]==['setup','2475','1024','64','31']
    rate=int(setup[5])
    assert rate>0
    assert body[:3]==body[3:6]
    accuracy=[]
    for i,r in enumerate(body[:3]):
        assert r[:2]==['error',str(i)]
        extreme,mean,value=map(float,r[2:])
        assert 0<mean<=extreme and math.isfinite(value)
        accuracy.append(dict(worst=extreme,mean=mean,checksum=value,peakAt120=extreme*120))
    assert accuracy[1]['worst']<1e-6<accuracy[0]['worst']<.0062
    assert .04<accuracy[2]['worst']<.06
    samples={}
    for kind,which,j,k,ticks,val in body[6:]:
        loc=(int(which),int(j),int(k))
        assert kind=='sample' and loc not in samples and int(ticks)>0
        samples[loc]=[int(ticks)*1e6/(rate*64),float(val)]
    assert len(samples)==2*3*31
    rows=[]
    for which in range(2):
        for k in range(3):
            times=[]
            for j in range(31):
                micros,value=samples[which,j,k]
                assert samples[1-which,j,k][1]==value and math.isfinite(value)
                times.append(micros)
            center=median(times)
            rows.append(dict(method=['table','sin','approx'][k],spread=bool(which),
                     medianUs=center,medianFrameSharePercent=center*.006,
                     p10=sorted(times)[3],p90=sorted(times)[27],trials=times))
    return dict(accuracy=accuracy,rate=rate,durations=rows,count=2475,phaseSteps=1024,
        casesEach=2475*64,frequencyHz=60,layoutsBytes=[4096,4096*2475],
        scope='한 장의 좌우 값 2475개를 구하는 데 걸린 CPU 시간이다. 그림, 메모리 만들기와 초기화, GPU 작업은 제외했다. 한 표와 같은 표를 여러 곳에 둔 조건을 교대로 실행했다. 캐시 적중률은 측정하지 않았다.')

def run():
    assert sha(sourcepath)==key and sha(P/'trials/079-reference-listening.json')=='fe0cdfa49fba619ca98203bc081a97eaa28cbfbbb1bd6357d4d64c3d5ec7f1b3'
    u=inventory()['Unity']
    mono=Path(u['editor']).parent/'Data/MonoBleedingEdge'
    exe=mono/'bin/mono.exe'
    mcs=mono/'lib/mono/4.5/mcs.exe'
    pins=dict(model=key,mono=sha(exe),compiler=sha(mcs),method=sha(Path(__file__)),engine=u['version'])
    folder=W/('festival079-'+key[:8]+pins['method'][:8])
    out=root/(folder.name+'.json')
    results=folder/'timing.csv'
    prog=folder/'sway.exe'
    if out.exists():
        assert read(out)['inputs']==pins and sha(results)==read(out)['measured']
        assert read(out)['results']==interpret(results.read_text().splitlines())
        print('Checked',sha(out))
        return
    folder.mkdir(exist_ok=True)
    env=dict(os.environ,TEMP=str(folder),TMP=str(folder))
    def call(*args):
        return subprocess.run([exe,*args],env=env,check=True,capture_output=True,cwd=folder,creationflags=subprocess.CREATE_NO_WINDOW).stdout
    name=folder/'paper.cs'
    if not name.exists():name.write_bytes(sourcepath.read_bytes())
    assert sha(name)==key
    if not prog.exists():call(mcs,'-optimize+','-out:sway.exe',name)
    if not results.exists():
        data=call(prog)
        with results.open('xb')as target:target.write(data)
    report=interpret(results.read_text().splitlines())
    store(out,dict(inputs=pins,binary=sha(prog),measured=sha(results),results=report))
    print(out,sha(out),[round(r['medianUs'],2)for r in report['durations']])

if __name__=='__main__':
    with reserve('festival079-local'):run()
