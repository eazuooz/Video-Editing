"""Episode-specific editorial decisions for the review batch.
Each entry binds a cited range (source ordinal in the verified registry) to a
narrated scene. A minus sign places the example after the Unity demonstration.
Explanations and real gameplay occupy separate, exclusive frames.
"""
from collection_clock import *
import math
CAP=Path(load(REVISION)['deliveryRoot']).parent/'unity-captures'
Q=CAP/'native-render-ds03-18-20261211'
# Per-scene source choices. Multiple viewpoints are retained in teaching order.
FILMS={
3:'mario0 -mario1 -mario2 -metroid0 -mario3 -celeste0 celeste0 mario1 mario2 metroid0 ghostsClassicArcade0 -ghostsCapcomTV0 zangief0 smash0 -smash1 -mario3 -metroid0 -mario1 .',
4:'finalFight0 finalFight0 -finalFight1 finalFight0 -armsRibbon1 -armsHelix0 -armsHelix1 armsRibbon0,armsRibbon1 -finalFight2 finalFight1 -iceborne0 smashRyuKazuya0 -finalFight0 . -iceborne1 iceborne0,iceborne4 finalFight0 . armsHelix1,finalFight2 .',
6:'residentEvil0 residentEvil0 residentEvil0 residentEvil0 -residentEvil1 sonic0 -luigi0 -residentEvil0 luigi1 -luigi0 . . residentEvil0,residentEvil1 .',
7:'celeste0 -celeste1 -celeste0 -kirby0 -kirby1 -celeste1 kirby0 kirby1 kidIcarus1 kidIcarus2 kirby1 .',
8:'smash0 -celeste0 -smash1 -smash0 foxOfficial0,falconOfficial0 metaKnightOfficial0 yoshiOfficial0 -celeste1 -ocarina0 ocarina1,ocarina2 ocarina0,ocarina1,ocarina2 . .',
9:'forza0 forza1 -rescue0 . rescue0 . forza2,forza3 -forza4 .',
10:'puyo0 puyo2 -puyo0 -puyo2 puyo2 -smash0 -puyo0 smash1 smash2,smash3 -smash1 -smash3 -puyo2 .',
11:'pit0,pit1 -pit2 -zero0 -zero0 pit2 -zero0 pit0,pit1 -pit2 .',
12:'cuphead0,cuphead1 cuphead1,cuphead0 puyo0 -smash0 -cuphead0,cuphead1 smashControlVideo0 smash0 smash1,smash2 -puyo0 .',
13:'kart0 kart0,kart1 -kart2 -hero1 peach0,hero0 -heroCommand0,heroCommand1 kart2,kart3 -kart1 -hero1 .',
14:'mario0 mario1 mario1,mario4 -smash6 smash2,smash3 smash3 -mario3 . mario3,mario2 .',
15:'sfB0 -sfD0 -sfB1 -sfD1 sfB0,sfD0 sfB1,sfD1 -smash0 -smash1 sfD0 .',
16:'salmon0 salmon1,salmon2 -salmon4 salmon2,salmon4 -salmon0 salmon5 -salmon1 -salmon4 finalWave0 .',
17:'resident0 -resident2 -resident0 resident1,resident2,resident0 zelda1,zelda0 -zelda0 -smash0 -smash0 .',
18:'kirby0 -kirby1 -kirby0 kirby1 linkBomb2,linkBomb1 -linkBomb2 pyraBlazing0,pyraBlazing2 -pyraLater1,pyraLater2 .'
}
# Editorial trims, within reviewed source windows, in seconds.
CROP={(3,2):(22,34),(3,4):(13,26),(3,5):(90,105),(3,6):(83,94),(3,8):(25,42),(3,16):(100,114),(3,17):(28,42),
(4,1):(9.2,19.4),(4,2):(23,37.8),(4,4):(38,56),(4,13):(10,23),(4,17):(38,56),
(6,1):(52,74),(6,2):(57,72),(6,3):(56.5,73.5),(6,4):(67,87.5),(6,8):(73,87),(6,10):(23,41),
(8,3):(254.25,265.5),(8,4):(228,246),(9,3):(100,116),(9,5):(86.5,112),
(11,3):(8,19),(11,6):(24,35.5),(12,4):(11,24),(12,9):(38,50)}
LABEL=dict(mario='슈퍼 마리오브라더스',metroid='메트로이드 드레드',celeste='셀레스트',ghostsClassicArcade='마계촌',ghostsCapcomTV='돌아온 마계촌',zangief='스트리트 파이터 6',finalFight='파이널 파이트 원',armsHelix='ARMS',armsRibbon='ARMS',iceborne='몬스터 헌터 월드 아이스본',smashRyuKazuya='대난투 얼티밋 · 류와 카즈야',foxOfficial='대난투 얼티밋 · 폭스',falconOfficial='대난투 얼티밋 · 캡틴 팔콘',metaKnightOfficial='대난투 얼티밋 · 메타 나이트',yoshiOfficial='대난투 얼티밋 · 요시')
# Seconds devoted to the supplied teaching graphics, in addition to Unity.
SLIDES={(7,1):4,(8,1):3,(10,1):4,(10,8):4,(11,1):4,(12,1):9,(12,2):7,(13,1):3,(13,5):8,(14,5):8,(15,1):4,(15,7):16,(15,8):15,(16,1):4,(16,2):4,(16,8):17,(17,1):6,(18,1):6,(18,4):5}
# Native events, in seconds, ending on the result rather than trailing empty holds.
ACTION={(9,4):(2,21),(9,6):(6,23),(9,9):(5,11.18),(10,7):(0,20),(11,6):(0,16)}
def specs(ep):
    i=int(ep[2:]);s,w,o=route(ep);t=load(w/'timeline-draft.json');b=load(s/'edit-blueprint.json');reg=load(s/'source-review.json')
    q=load(s/'editorial-observation-20261211.json').get('nativeActionWindows') or load(s/'native-observation-20261211.json')['cuts']
    jobs={j['cutId']:j for j in load(Q/'queue.json')['jobs'] if j['slug']==ep}; cuts=[]
    for (sid,r),code in zip(t['scenes'].items(),FILMS[i].split(),strict=True):
        k=int(sid);a,z=r['frameRange'];duration=z-a
        views=[]
        for token in code.lstrip('-').split(','):
            if token=='.':break
            key,idx=token[:-1],int(token[-1]);v=reg[key]
            left,right,*_=v['verifiedWindows'][idx]
            if (i,k) in CROP:left,right=CROP[i,k]
            views.append((key,left,right))
        native=None;slides=[];minimum=0
        if sid in jobs:
            j=jobs[sid];v=q[sid]
            x,y=v.get('nativeWholeActionFrames') or v.get('nativeWindowHintFrames') or [v.get('requiredStartFrame',0),v.get('requiredEndFrameExclusive')]
            if (i,k) in ACTION:x,y=[round(f*60) for f in ACTION[i,k]]
            if not views and y-x>duration:x=y-duration
            minimum=y-x;assert 0<=x<y<=j['frames'],(ep,sid,j['frames'],x,y)
            native=(x,y,j['frames'])
        else:
            slides=[f for f in b['scenes'][sid]['beats'] if f['kind'] in ('plate','diagram') and Path(f['assetPath']).is_file() and (f['kind']=='diagram' or Path(f['assetPath']).suffix=='.png' or (i,k)==(13,1))]
            if (i,k) in SLIDES:
                minimum=round(SLIDES[i,k]*60)
                assert slides,(ep,k,'slide')
            if not views:assert slides;minimum=duration
        gmin=0 if native or minimum else duration
        if views and not native and not slides:gmin=duration
        capacity=sum(math.floor((b-a)*60+.01) for _,a,b in views)
        maxplay=capacity*(1 if i in [6,9,17] else 3)
        if views and not native and not slides and maxplay<duration:maxplay=capacity*3
        if not native and not slides:assert views and maxplay>=duration,(ep,k,capacity,duration)
        if views and duration-maxplay>minimum:minimum=duration-maxplay
        if not views:minimum=duration
        cuts.append(dict(ep=ep,sid=sid,idx=k,duration=duration,minimum=minimum,native=native,slides=slides,views=views,maxplay=maxplay,capacity=capacity,gmin=gmin,after=code.startswith('-'),title=r['title'],extra=0))
    return cuts
if __name__=='__main__':
    for e in REMAIN:
        try:
            c=specs(e)
            print(e,round((sum(x['minimum'] for x in c)-.4*sum(x['duration']for x in c))/60,1),[(x['sid'],x['minimum']-x['duration'])for x in c if x['minimum']>x['duration']])
        except Exception as exc:print(e,str(exc))


FLEX={9,14,17,18}
def layout(ep):
    cuts=specs(ep);i=int(ep[2:]);length=sum(c['duration'] for c in cuts)
    # Leave room for a guided comparison once the original animation has finished.
    for c in cuts:
        c['ex']=c['minimum']
        c['room']=max(0,c['duration']-c['minimum']-max(c['gmin'],min(300,c['capacity'])))
        if not c['native'] and not c['slides']:c['room']=0
        if i==13 and c['idx']==6:c['room']=0
    if i in FLEX:
        for c in cuts:
            if c['room'] and c['native']:c['ex']+=min(c['room'],60)
    else:
        left=length-round(length*.6)-sum(c['ex'] for c in cuts);assert left>=0
        for c in sorted(cuts,key=lambda c:c['capacity']-c['duration']+c['ex']):
            if not left:break
            # Resist expanding a replay where the accompanying explanation can use that time.
            n=min(left,c['room'],max(0,c['duration']-c['capacity']-c['ex']))
            c['ex']+=n;c['room']-=n;left-=n
        while left:
            active=[c for c in cuts if c['room']>0]
            assert active,(ep,left)
            inc=max(1,left//len(active))
            for c in active:
                n=min(inc,left,c['room']);c['ex']+=n;left-=n;c['room']-=n
    if ep=='DS06':
        # Let the next demonstration enter on the final clause, then return to
        # the real-time shot. No change to the narration, chapter or body clocks.
        previous,following=cuts[8:10]
        shift=previous['duration']-previous['capacity']
        assert 0<shift<120 and following['after']
        previous['ex']+=shift
        previous['bridge']=(following['sid'],shift)
        following['ex']-=shift;following['skipBridge']=shift
    return cuts
def gameplay(c,reg):
    seconds=c['duration']-c['ex']
    if not seconds:return []
    assert seconds<=c['maxplay']
    lens=[math.floor((b-a)*60+.01) for k,a,b in c['views']]
    # Preserve both ends of a two-part comparison; never loop an action.
    left=seconds;ret=[]
    if (c['ep'],c['sid'])==('DS17','04'):
        # Keep the full entry and door sequence; end in the destination.
        lens[-1]=seconds-sum(lens[:-1])
        assert 180<=lens[-1]<=1200
    if (c['ep'],c['sid'])==('DS06','13'):
        # Preview the corridor, compare the new room, then let the walk play
        # without interruption. Avoid a fractional-second door replay.
        key,a,b=c['views'][0]
        intro=seconds-sum(lens)
        assert 180<=intro<=300
        c={**c,'views':[(key,a,a+intro/60),c['views'][1],c['views'][0]]}
        lens=[intro,lens[1],lens[0]]
    for ix,(key,a,b) in enumerate(c['views']):
        size=min(left,round(seconds*lens[ix]/sum(lens))) if ix<len(lens)-1 else left
        left-=size;normal=min(size,lens[ix]);extra=size-normal
        if not normal:continue
        tag=reg[key].get('label') or LABEL.get(key) or reg[key].get('title')
        if key in LABEL and not reg[key].get('label'):tag=LABEL[key]
        if not tag:tag='대난투 스매시브라더스 얼티밋'
        if key.endswith('Official'):tag=LABEL[key]+' · 캐릭터 소개'
        if c['ep']=='DS18' and key=='pyraLater':tag='대난투 얼티밋 · 전투 장면'
        action=c['ep']+'-'+c['sid']+'-'+str(ix)
        def row(start,count,rate):
            return dict(scene=c['sid'],kind='game',source=key,offset=start,frames=count,rate=rate,label=tag,actionId=action,nativeActionId=action,sourceSha256=reg[key]['sha256'],purpose=c['title'],slowDetail=c['title'] if rate<1 else '')
        if (c['ep'] in ('DS06','DS17') and extra):
            # Observe the approach again at real speed to preserve the actual wait.
            assert 180<=extra<=normal
            ret.append(row(a,normal,1))
            tag+=' · 다시 보기'
            ret.append(row(a+(normal-extra)/60,extra,1));continue
        if extra and extra<90 and normal>=240:
            delta=90-extra;normal-=delta;extra+=delta
        ret.append(row(a,normal,1))
        if extra:
            speed=.5 if extra<=2*normal else .25
            assert speed*extra<=normal
            ret.append(row(a+(normal-extra*speed)/120,extra,speed))
    return ret
def explanation(c,reg):
    count=c['ex']
    if count==0:return []
    ep=c['ep'];sid=c['sid'];out=[]
    def piece(p,n,at,hold=False,kind='unity',caption=''):
        assert n>0 and p.is_file(),p
        out.append(dict(scene=sid,kind=kind,frames=n,asset=str(p),startFrame=at,hold=hold,purpose=c['title'],note=caption))
    if c.get('bridge'):
        target,n=c['bridge']
        assert count==n
        piece(Q/ep/target/'unity.mp4',n,0)
    elif c['native']:
        d=Q/ep/sid
        if ep=='DS03' and sid in ('02','12','14','15'):
            d=CAP/'native-ds03-guides-v7'/ep/sid
            if sid=='02':d=CAP/'native-ds03-guides-v8'/ep/sid
            if sid=='12' and (CAP/'native-ds03-guides-v9'/ep/sid/'render-success.json').exists():d=CAP/'native-ds03-guides-v9'/ep/sid
        path=d/'unity.mp4';proof=load(d/'render-success.json')
        a,b,limit=c['native'];assert proof['status']=='complete' and proof['fps']==60 and proof['totalFrames']==limit
        if c.get('skipBridge'):
            assert a==0
            a=c['skipBridge']
        full=min(count,limit-a);assert full>=b-a
        piece(path,full,a)
        if count>full:
            # Revisit the event only once, paused on the actual illustrated result.
            rest=count-full
            if rest>=300:
                replay=min(rest,full);piece(path,replay,a,False,'unity','다시 보기');rest-=replay
            if rest:piece(path,rest,96 if (ep,sid)==('DS03','17') else min(limit-1,b-1),True,'unity','정지 관찰' if rest>90 else '')
    else:
        slides=c['slides'];assert slides,(ep,sid,count)
        if (int(ep[2:]),c['idx']) in [(12,1),(14,5),(17,1),(18,1)]:
            slides=[x for x in slides if x['kind']=='diagram']
        if ep=='DS15' and sid=='07':slides=slides[:1]
        for ix,x in enumerate(slides):
            n=round(count*(ix+1)/len(slides))-round(count*ix/len(slides))
            path=Path(x['assetPath']);kind=x['kind']
            if x.get('assetSha256'):assert sha(path)==x['assetSha256'],path
            if kind=='plate':
                at=x.get('assetFrame',0)
                piece(path,n,at,path.suffix=='.mp4','plate','정지 관찰' if path.suffix=='.mp4' else '')
            else:
                a,b=x.get('assetFrames',[x.get('assetFrame'),x.get('assetEndFrame')])
                piece(path,min(n,b-a),a,False,'diagram')
                if n>b-a:piece(path,n-(b-a),b-1,True,'diagram','핵심 수치')
    return out
def plan(ep):
    s,w,o=route(ep);reg=load(s/'source-review.json')
    brand=load(paths('DS01')[1]/'branding-inputs.json')
    rows=[dict(kind='brand',scene='start',asset=brand['path'],frames=120,startFrame=0,purpose='얌얌코딩')]
    cuts=layout(ep)
    for c in cuts:
        g=gameplay(c,reg);u=explanation(c,reg)
        if c['ep']=='DS18' and c['idx']==7 and len(g)>1:seq=g[:1]+u+g[1:]
        elif c['ep']=='DS15' and c['idx']==6 and len(g)>1:seq=g[:1]+u+g[1:]
        else:seq=u+g if c['after'] else g+u
        assert sum(r['frames'] for r in seq)==c['duration'],(ep,c['sid'])
        rows.extend(seq)
    rows.append(dict(kind='member',scene='end',asset=brand['path'],frames=600,startFrame=round(brand['memberOffset']*60),purpose='멤버십'))
    total=sum(r['frames']for r in rows)-720;game=sum(r['frames'] for r in rows if r['kind']=='game')
    assert int(ep[2:]) in FLEX or round(total*.6)==game
    assert total==load(w/'timeline-draft.json')['clock']['bodyFrames']
    assert load(w/'captions/caption-layout.json')['geometryPassed']
    return dict(episode=ep,segments=rows,bodyFrames=total,gameFrames=game,flexibleRatio=int(ep[2:]) in FLEX,reviewOnly=True,userApproved=False)
