import pilot059 as driver
from pilot059 import *
import narrate
import numpy as np
import score059

tested='paper059-a66cada14a1dc5a6'
pre='7ed1d32fa37f718c43ff14878c7de965946c7178e157ea45b814f759537c47bb'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='ebddb661a0d54840e6b226813c667099f275dec01ff82e77714a1109cce510b2'
    assert cfg['model']==sha(P/'islands059.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogIslands059.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot059.py') and sha(P/'score059.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==631 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def numbers(s):
    i=s['id'];v=s['view'];u=s['u']
    if v<3:return
    if v in (3,4,9) or i>=55:
        x=419+242*u if i==58 else 661-121*u if i==59 else 540
        cells=2 if i<=32 else 4
        for j in range(s['count']):
            yield x+(j-(cells-1)/2)*173,866,s['digits'][j]
        return
    if v==6:
        for j in range(4):
            yield 280.5+173*j,359,s['first'][j]
        y=671
    else:
        y=400
    if i in (35,36,46):
        for j in range(4 if i==46 else 2):
            yield 280.5+173*j,762,s['first'][j]
    for j in range(s['count']):
        if i==46 and j==1 and 0<u<.96:continue
        if i==52 and j<2 and s['tick']<78:
            sign=1-2*j
            yield 280.5+173*(j+sign*u),y-sign*math.sin(math.pi*u)*108,s['first'][j]
        else:
            yield 280.5+173*j,y,s['digits'][j]

def bar_samples(x,y,digit):
    masks=('abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg')
    for ch,(dx,dy) in zip('abcdefg',[(0,-50),(25,-25),(25,25),(0,50),(-25,25),(-25,-25),(0,0)],strict=True):
        yield round(x+dx),round(y+dy),ch in masks[digit]

def measure():
    folder=W/tested
    old='paper059-59a90dc2d39028d5'
    prev=read(root/(old+'.json'))
    assert sha(root/(old+'.json'))=='d7bc6781703e370826aaab48b75c5901900c785dbf83a1a6f78706c5cb895082'
    stats=(folder/'geometry.txt').read_text('utf8').strip()
    assert stats.splitlines()==['73,68,0.500000','182,288,0.500000']
    changes=[];count=0;ends={};low=511;high=0
    for j,s in enumerate(pilot_rows()):
        file=f'{j:05}.png'
        assert sha(W/old/file)==prev['frames'][file]
        if sha(folder/file)!=prev['frames'][file]:changes.append(j)
        with Image.open(folder/file)as im:
            for x,y,digit in numbers(s):
                for tx,ty,on in bar_samples(x,y,digit):
                    r,g,b=im.getpixel((tx,ty))[:3]
                    assert (r+g<246)==on,(j,x,y,digit,tx,ty,on,r,g,b)
                    if on:high=max(high,r+g)
                    else:low=min(low,r+g)
                count+=1
            if s['id'] in (25,32,39,40,42,45,46,48,52,54,57,60,62) and s['tick']==score059.TICKS[s['id']]:
                ends[str(s['id'])]=dict(values=[x[2]for x in numbers(s)],sum=s['total'],island=s['island'],apples=s['apples'],ore=s['ore'],valid=s['valid'])
    assert changes==list(range(468,496)),changes
    assert ends['39']['values']==[2,5,1,8] and ends['40']['values']==[2,7,1,0] and ends['40']['sum']==10
    assert ends['48']['values']==[2,6,1,8] and ends['48']['valid']==0 and ends['48']['sum']==9
    assert ends['57']['values']==[5,2,1,8] and ends['57']['valid'] and ends['57']['apples']==2
    return dict(samples=len(pilot_rows()),numbers=count,barPixels=count*7,backgroundMinRG=low,barMaxRG=high,changed=changes,geometry=stats,ends=ends)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(59)
    draft=P/'drafts/059-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/059-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/SozuVdkxdE8/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==15360 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*15360)<=pts<round(z*15360)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        assert len(seq)==len(set(seq))==v['frames']==round((z-a)*60)
        assert len(set(pixels))==len(seq)
        assert seq==list(range(round(a*15360),round(z*15360),256))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==2280
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '이어 하기를 뜻하는 둥근 화살표와 암호 종이를 왼쪽과 오른쪽에 둔다. 두 선택을 차례로 강조한다.',
        '배터리가 달린 팩과 별도의 종이를 함께 보였다. 전원 표시가 빨간색으로 바뀌고 화면이 꺼진 뒤에도 종이의 세 줄은 남았다.',
        '2번 섬에서 빨간 인물이 광산 옆에 서 있다. 광석 3개와 사과 5개를 채웠지만 종이에는 2와 5만 적었다.',
        '섬 번호와 사과 수가 돌아왔다. 위치를 적을 칸은 없어 빨간 인물이 선착장에 나타나고 빈 광석 세 칸은 채워지지 않는다.',
        '2와 5에 첫 종이 번호 1을 보탠 합이 8로 보인다. 사과 7개로 바꾸면 합이 10이 되고 맨 뒤에는 0만 남는다.',
        '첫 종이 2518과 둘째 종이 2529의 맨 앞 두 칸은 같다. 두 숫자를 강조하며 섬 번호와 사과 다섯 개를 한 번에 대조한다.',
        '5를 6으로 잘못 베끼는 장면을 원래 종이와 나란히 뒀다. 새 합은 빨간 9이고 종이에 남긴 수는 8이다.',
        '노랑 2와 하늘색 5가 자리를 맞바꾼다. 합은 똑같이 8이라 통과했지만 황토색 5번 섬에 사과 두 개만 돌아온다.',
        '첫 종이를 받은 친구는 초록색 2번 섬에서 다시 사과 다섯 개를 받는다. 광석 수를 담으려면 종이에 한 칸이 더 필요하다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogIslands059.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 섬과 사과 · 확인 숫자로 한 자리 오기와 두 자리 교환 비교')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(59,p,inventory())==info['checks']
    guide=root/'paper-guide-ebddb69cec3e06b0/frames.json'
    assert sha(guide)=='084942f9ee090225fa4a207227c5825e9ba2895ba95f01cb3f774a05de461034'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid059.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==156
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/059.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(59)
    plate=root/(tested+'.jpg')
    prev=root/'paper059-59a90dc2d39028d5.json'
    oldguide=root/'paper-guide-d7bc6767bcd2f35d/frames.json'
    rec=dict(n=59,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot059.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(40,'이어 하기'),(61,'암호 받기'),(76,'배터리'),(97,'전원 끄기'),(162,'광석과 사과'),(201,'두 칸에 저장'),(221,'이전 위치는 미상'),(246,'선착장에서 재개'),(267,'사과만 복원'),(354,'확인 숫자'),(378,'합이 10인 예'),(422,'두 종이 비교'),(452,'잘못 베낀 곳'),(462,'9와 8'),(482,'자리바꿈'),(501,'같은 합'),(548,'다른 섬과 사과 수'),(578,'친구에게 전달'),(630,'광석 칸 추가')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='기록과 복원, 잘못 옮긴 숫자와 자리바꿈')],
       observation='합이 10이면 맨 뒤 한 자리 0만 남는다. 자리를 옮기는 중 2와 5가 어둠에 묻혀 색지를 붙였다. 시험 장면 중 자리바꿈 28장만 달라졌고 숫자 1,802곳의 획 12,614개와 안내 표본 156장 및 수정 부분을 대조했다.',
       previous=dict(capture=prev.name,sha256=sha(prev),guide=oldguide.relative_to(root).as_posix(),guideSha=sha(oldguide)),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/059.json',rec);print(h)
if __name__=='__main__':lock()
